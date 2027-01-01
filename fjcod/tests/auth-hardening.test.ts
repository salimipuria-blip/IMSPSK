/*
 * Adversarial checks on the sign-in path as it exists today.
 *
 * These are written from the attacker's side, not from the happy path: what happens when the
 * guess limit is weaponised against every user, when a tampered backup hands two accounts the
 * same password, when a departed employee keeps a valid password, and when an old password is
 * reused. `docs/AUTH_HARDENING_ARGO2ID.md` records what is *not* fixed yet (the password-only
 * login and the SHA-256 KDF); everything asserted here is behaviour the code must keep.
 */
import { describe, expect, it } from 'vitest';
import * as store from '../src/core/store';
import { hashPassword } from '../src/lib/crypto';

const { getDB } = store;
const unlock = () => { getDB().authGuard = { fails: 0, lockedUntil: 0 }; };

describe('sign-in hardening', () => {
  it('locks *every* account, not just the attacked one — a documented denial-of-service', () => {
    // Password-only sign-in means the throttle cannot be per-account: there is no account
    // chosen up front. Five guesses therefore lock the whole terminal for a minute, which a
    // stranger with physical access can repeat. Asserted so the trade-off stays visible.
    store.logout();
    unlock();
    for (let i = 0; i < 5; i++) expect(store.login(`guess-${i}`).ok).toBe(false);
    const victim = store.login('fx-owner-0');
    expect(victim.ok).toBe(false);
    if (!victim.ok) expect(victim.error).toMatch(/صبر/);
    expect(store.currentUser()).toBeNull();
    expect(getDB().audit.filter((entry) => entry.action === 'auth.fail')).not.toHaveLength(0);
    unlock();
  });

  it('releases the lock once the window passes instead of bricking the terminal', () => {
    unlock();
    getDB().authGuard = { fails: 5, lockedUntil: Date.now() - 1 };
    const res = store.login('fx-owner-0');
    expect(res.ok).toBe(true);
    store.logout();
    unlock();
  });

  it('clears the failure counter after a success, so a legitimate login resets the window', () => {
    unlock();
    for (let i = 0; i < 4; i++) store.login(`wrong-${i}`);
    expect(getDB().authGuard.fails).toBe(4);
    expect(store.login('fx-owner-0').ok).toBe(true);
    expect(getDB().authGuard.fails).toBe(0);
    store.logout();
    // four more failures still must not reach the limit
    for (let i = 0; i < 4; i++) store.login(`wrong-b-${i}`);
    expect(getDB().authGuard.lockedUntil).toBe(0);
    unlock();
  });

  it('refuses to sign anyone in when two accounts share one password (tampered backup)', () => {
    // An attacker who can hand the shop a modified backup could give two non-owner accounts the
    // hash of a password they know. Password-only sign-in cannot tell which account is meant, so
    // the only safe answer is "none" — and the message must not name the accounts.
    unlock();
    expect(store.login('fx-owner-0').ok).toBe(true);
    const clean = store.exportBackup();
    const backup = JSON.parse(clean);
    const shared = { salt: 'a'.repeat(32), passwordHash: hashPassword('planted-password', 'a'.repeat(32)) };
    const victims = backup.users.filter((u: { active: boolean; role: string }) => u.active && u.role !== 'owner').slice(0, 2);
    expect(victims).toHaveLength(2);
    victims.forEach((u: Record<string, unknown>) => Object.assign(u, shared));
    store.importBackup(JSON.stringify(backup));
    store.logout();
    unlock();
    const res = store.login('planted-password');
    expect(res.ok).toBe(false);
    if (!res.ok) {
      expect(res.error).toMatch(/بیش از یک کاربر/);
      expect(res.error).not.toMatch(/u-/);
    }
    expect(store.currentUser()).toBeNull();
    // restore the fixture database for the remaining cases
    unlock();
    expect(store.login('fx-owner-0').ok).toBe(true);
    store.importBackup(clean);
    store.logout();
    unlock();
  });

  it('stops honouring the password of a deactivated account', () => {
    unlock();
    expect(store.login('fx-owner-0').ok).toBe(true);
    const cashier = getDB().users.find((u) => u.id === 'u-cashier-2')!;
    store.saveUser({ id: cashier.id, name: cashier.name, role: cashier.role, active: false,
      monthlyTarget: cashier.monthlyTarget, commissionPct: cashier.commissionPct });
    store.logout();
    unlock();
    const res = store.login('fx-cashier-2');
    expect(res.ok).toBe(false);
    expect(store.currentUser()).toBeNull();
    // leave the fixture as the rest of the suite expects it
    store.login('fx-owner-0');
    store.saveUser({ id: cashier.id, name: cashier.name, role: cashier.role, active: true,
      monthlyTarget: cashier.monthlyTarget, commissionPct: cashier.commissionPct });
    store.logout();
    unlock();
  });

  it('retires the previous password the moment it is changed', () => {
    unlock();
    expect(store.login('fx-manager-0').ok).toBe(true);
    store.changeOwnPassword('fx-manager-0', 'manager-4321');
    store.logout();
    unlock();
    expect(store.login('fx-manager-0').ok).toBe(false);
    unlock();
    expect(store.login('manager-4321').ok).toBe(true);
    store.changeOwnPassword('manager-4321', 'fx-manager-0');
    store.logout();
    unlock();
  });
});
