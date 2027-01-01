/*
 * Adversarial checks on sign-in, written from the attacker's side.
 *
 * The architecture under test: username-first login, Argon2id with a PHC hash string, per-account
 * and global attempt budgets, and an invisible upgrade of legacy SHA-256 hashes on the first
 * successful sign-in. Design and measurements: `docs/AUTH_HARDENING_ARGO2ID.md`.
 */
import { describe, expect, it } from 'vitest';
import * as store from '../src/core/store';
import { ARGON2_PARAMS, hashPassword as legacyHash, parsePhc } from '../src/lib/crypto';

const { getDB } = store;
const unlock = () => { getDB().authGuard = { fails: 0, lockedUntil: 0, accounts: {} }; };
/** Puts the owner back on the fixture password, so no test depends on another test's upgrade. */
const signInOwner = async () => {
  const owner = getDB().users.find((u) => u.id === 'u-owner')!;
  owner.salt = 'fixture-owner-salt';
  owner.passwordHash = legacyHash('fx-owner-0', owner.salt);
  return store.login('owner', 'fx-owner-0');
};

describe('sign-in hardening', () => {
  it('answers an unknown username exactly like a wrong password', async () => {
    unlock();
    const unknown = await store.login('nobody-here', 'whatever');
    const wrong = await store.login('owner', 'definitely-wrong');
    expect(unknown.ok).toBe(false);
    expect(wrong.ok).toBe(false);
    if (!unknown.ok && !wrong.ok) expect(unknown.error).toBe(wrong.error);
    unlock();
  });

  it('spends the same work for an unknown username as for a real one', { timeout: 60_000 }, async () => {
    // Timing is the whole point of burnVerificationTime(): if "no such user" returned early, an
    // attacker could enumerate accounts with a stopwatch instead of a password. Measured, not
    // assumed — both paths must run one full Argon2id verification.
    unlock();
    const time = async (username: string) => {
      const started = performance.now();
      await store.login(username, 'wrong-password-for-timing');
      return performance.now() - started;
    };
    // Upgrade the owner to Argon2id first, otherwise this would compare a 17 ms legacy
    // verification against a 274 ms Argon2id burn and measure the wrong thing.
    expect((await store.login('owner', 'fx-owner-0')).ok).toBe(true);
    store.logout();
    unlock();
    await time('owner'); // warm the WASM module so the first call is not the slow one
    const known = await time('owner');
    const unknown = await time('a-username-that-does-not-exist');
    const floor = 40; // ms; a bare comparison returns in well under 1 ms
    expect(known).toBeGreaterThan(floor);
    expect(unknown).toBeGreaterThan(floor);
    expect(Math.max(known, unknown) / Math.min(known, unknown)).toBeLessThan(3);
    unlock();
  });

  it('locks the attacked account without locking everybody else', async () => {
    unlock();
    for (let i = 0; i < 5; i++) expect((await store.login('cashier-2', `guess-${i}`)).ok).toBe(false);
    const locked = await store.login('cashier-2', 'fx-cashier-2');
    expect(locked.ok).toBe(false);
    if (!locked.ok) expect(locked.error).toMatch(/قفل/);
    // the neighbour is unaffected — this is the denial-of-service the old global-only lock allowed
    expect((await store.login('owner', 'fx-owner-0')).ok).toBe(true);
    store.logout();
    getDB().authGuard = { fails: 0, lockedUntil: 0, accounts: {} };
  });

  it('still throttles globally, well above the per-account budget', { timeout: 90_000 }, async () => {
    unlock();
    // 20 misses spread across accounts: each account stays under its own limit, the global budget
    // has to catch the script.
    for (let i = 0; i < 20; i++) await store.login(`ghost-${i}`, 'nothing');
    const res = await store.login('owner', 'fx-owner-0');
    expect(res.ok).toBe(false);
    if (!res.ok) expect(res.error).toMatch(/صبر/);
    expect(store.currentUser()).toBeNull();
    unlock();
  });

  it('upgrades a legacy SHA-256 hash to Argon2id on the first successful sign-in', async () => {
    unlock();
    // Force a legacy hash for this test instead of relying on the seed still being legacy: other
    // tests in this file may already have upgraded the same fixture account.
    const legacyUser = getDB().users.find((u) => u.id === 'u-owner')!;
    legacyUser.passwordHash = legacyHash('legacy-fixture-pass', legacyUser.salt);
    const before = legacyUser.passwordHash;
    expect(before.startsWith('$argon2id$')).toBe(false);
    expect((await store.login('owner', 'legacy-fixture-pass')).ok).toBe(true);
    const after = getDB().users.find((u) => u.id === 'u-owner')!;
    expect(after.passwordHash.startsWith('$argon2id$')).toBe(true);
    const params = parsePhc(after.passwordHash)!;
    expect(params.memorySize).toBe(ARGON2_PARAMS.memorySize);
    expect(params.iterations).toBe(ARGON2_PARAMS.iterations);
    expect(after.salt).not.toBe('u-owner-salt');
    // the password still works, and signing in again does not re-hash an Argon2id hash
    store.logout();
    unlock();
    expect((await store.login('owner', 'legacy-fixture-pass')).ok).toBe(true);
    expect(getDB().users.find((u) => u.id === 'u-owner')!.passwordHash).toBe(after.passwordHash);
    store.logout();
    unlock();
  });

  it('refuses a hash whose parameters were edited below the floor', async () => {
    // An attacker who can edit a backup could try to force verification under trivial parameters
    // (m=8 KiB, t=1). verifyPasswordAny must fail closed instead of honouring it.
    unlock();
    expect((await signInOwner()).ok).toBe(true);
    const user = getDB().users.find((u) => u.id === 'u-owner')!;
    const downgraded = user.passwordHash.replace(/m=\d+,t=\d+,p=\d+/, 'm=8,t=1,p=1');
    user.passwordHash = downgraded;
    store.logout();
    unlock();
    const res = await store.login('owner', 'fx-owner-0');
    expect(res.ok).toBe(false);
    expect(store.currentUser()).toBeNull();
    unlock();
  });

  it('keeps usernames unique when a tampered backup repeats one', async () => {
    unlock();
    expect((await signInOwner()).ok).toBe(true);
    const clean = store.exportBackup();
    const backup = JSON.parse(clean);
    const victim = backup.users.find((u: { id: string }) => u.id === 'u-cons-1');
    victim.username = 'owner'; // try to shadow the owner's login name
    await store.importBackup(JSON.stringify(backup));
    const names = getDB().users.map((u) => u.username);
    expect(new Set(names).size).toBe(names.length);
    expect((await store.login('owner', 'fx-cons-1')).ok).toBe(false); // the impostor cannot be reached
    await store.importBackup(clean);
    store.logout();
    unlock();
  });

  it('stops honouring the password of a deactivated account', async () => {
    unlock();
    expect((await signInOwner()).ok).toBe(true);
    const cashier = getDB().users.find((u) => u.id === 'u-cashier-2')!;
    await store.saveUser({ id: cashier.id, name: cashier.name, role: cashier.role, active: false,
      monthlyTarget: cashier.monthlyTarget, commissionPct: cashier.commissionPct });
    store.logout();
    unlock();
    expect((await store.login('cashier-2', 'fx-cashier-2')).ok).toBe(false);
    expect(store.currentUser()).toBeNull();
    expect((await signInOwner()).ok).toBe(true);
    await store.saveUser({ id: cashier.id, name: cashier.name, role: cashier.role, active: true,
      monthlyTarget: cashier.monthlyTarget, commissionPct: cashier.commissionPct });
    store.logout();
    unlock();
  });

  it('retires the previous password the moment it is changed', async () => {
    unlock();
    expect((await store.login('manager', 'fx-manager-0')).ok).toBe(true);
    await store.changeOwnPassword('fx-manager-0', 'manager-4321');
    store.logout();
    unlock();
    expect((await store.login('manager', 'fx-manager-0')).ok).toBe(false);
    expect((await store.login('manager', 'manager-4321')).ok).toBe(true);
    // and a password already used by another account is still refused (password = identity is gone,
    // but reuse would let one leaked password open two panels)
    await expect(store.changeOwnPassword('manager-4321', 'fx-owner-0')).rejects.toThrow();
    await store.changeOwnPassword('manager-4321', 'fx-manager-0');
    store.logout();
    unlock();
  });
});
