# fjcod sign-in: measured weaknesses and the Argon2id migration design

Status: **implemented 2027-01-01 (round four).** New and changed passwords are Argon2id with the
parameters below; sign-in is username-first; a legacy SHA-256 hash is upgraded on the first
successful sign-in. `tests/test_audit_contract.py::RandomnessHygiene` now asserts the as-built
properties and `fjcod/tests/auth-hardening.test.ts` (9 tests) covers every attack listed in §5.
What remains is the *deletion* of the legacy verification path once no legacy hash is left.

## 1. What is measured (not assumed)

All numbers below were produced on this machine, medians of 5 runs.

| Quantity | Measured | Source |
|---|---|---|
| Current KDF cost, one password | **17.2 ms** (2000 × pure-JS SHA-256) | `node --experimental-strip-types` against the real `src/lib/crypto.ts` |
| Cost of one sign-in attempt today | **≈138 ms** (8 active accounts × 17.2 ms) | `login()` verifies every active user |
| Argon2id `m=19 MiB, t=2, p=1` (OWASP minimum) | 65.1 ms/hash | `hash-wasm`, `/tmp/audit/bench/bench.mjs` |
| Argon2id `m=64 MiB, t=3, p=1` (OWASP recommended) | **274.2 ms/hash** | same |
| Argon2id `m=46 MiB, t=1, p=1` | 94 ms/hash | same |
| What raising the iteration count would buy | 600 000 SHA-256 iterations ≈ **5.1 s** per sign-in, still GPU-friendly | linear extrapolation from the 17.2 ms measurement |

Two conclusions follow, and they explain the order of work:

1. **The KDF is not the first problem; the login design is.** With password-only sign-in the
   cost multiplies by the number of active accounts. Pasting Argon2id at 274 ms into that loop
   gives **2.2 seconds per attempt** for this shop — unusable, and it would invite someone to
   "fix" it by lowering the parameters. Remove the O(N) first.
2. **Memory-hardness is the point, not the iteration count.** 2000 (or 600 000) rounds of
   SHA-256 is a GPU problem: the current 17.2 ms/hash means ~58 guesses per second per JS
   thread, but a desktop GPU evaluates SHA-256 in the billions per second, so the same hash
   falls at 10⁵–10⁶ guesses/second. Argon2id's 64 MiB working set is what makes that hardware
   advantage expensive. The local-first design stores password hashes in the browser's
   `localStorage`, so a stolen laptop or a backup file *is* the threat model — there is no
   server-side rate limit in front of these hashes.

## 2. Target architecture

### 2.1 Step 1 — identify the account before hashing (removes O(N))

* Add `username` to `User` (unique, case-insensitive, `migrate()` backfills from the audit log
  / name slug for existing shops, with a one-time "you are <name>, confirm" screen).
* `login(username, password)` hashes **once**.
* Keep the shared-password invariant as a consequence, not a mechanism: password uniqueness
  across accounts can then be dropped (it was only there so a password could identify a
  user), which also removes the "this password belongs to several users" message entirely.
* The login screen gains a username field; the seeded demo accounts already have stable names.

### 2.2 Step 2 — Argon2id with a self-describing hash

Stored format (PHC string, so parameter changes never need a schema migration):

```
argon2id$v=19$m=65536,t=3,p=1$<salt-b64>$<hash-b64>
```

* Library: `hash-wasm` (WASM, ~40 KB, no native build). WebAssembly does **not** require a
  secure context, so the plain-HTTP LAN deployments this app supports keep working — unlike
  `crypto.subtle`, which is why the current pure-JS SHA-256 exists.
* Parameters: `m=64 MiB, t=3, p=1` (OWASP recommended, 274 ms measured). For very low-end
  hardware the app may step down to `m=46 MiB, t=2` (≈150 ms) **once**, at hash creation
  time, and record the chosen parameters in the hash string.
* If WASM is unavailable the app must refuse to *create* new hashes and say so, rather than
  silently falling back to something weaker — the same rule `randomSalt()` already follows.
* `login()` becomes async: the store's sign-in path and `Login.tsx` change shape. This is the
  bulk of the work and touches every test that calls `login()` (25 call sites today).

### 2.3 Step 3 — migrate on login, then delete the old path

* `verifyPassword()` dispatches on the prefix: `argon2id$…` → Argon2id, bare 64-hex → legacy
  SHA-256 path.
* On a successful **legacy** verification, immediately re-hash with Argon2id using the current
  parameters and persist (a "rehash on login" upgrade). No forced password reset, no downtime.
* `initial-passwords.ts` and the seeded demo users produce Argon2id hashes from day one.
* When `users.filter(u => isLegacy(u.passwordHash))` is empty — or after a hard cut-off
  release — delete `hashPassword`, `verifyPassword`'s legacy branch and `hash-wasm`'s
  dependency on `ITERATIONS`. The debt-guard test above is removed in the same commit.

## 3. Threat model the migration must satisfy

| Attacker | Today | After |
|---|---|---|
| Stole a phone/laptop with a signed-out shop | 17.2 ms per guess in JS; a GPU hash-cracking rig clears 8-account dumps in seconds | 274 ms per guess with a 64 MiB memory cost per parallel lane |
| Has the `localStorage` JSON but not the device | same | same |
| Can guess offline with a wordlist | 2000 SHA-256 rounds ≈ nothing | OWASP-recommended memory-hard cost |
| Tries to enumerate accounts | password-only login: no enumeration, but a shared password is disclosed | username-first: enumeration becomes possible → identical error text and a constant-time compare are required (also a test) |
| Brute-forces through the UI | global 5-attempt lock, 60 s (works, and locks every account — see below) | unchanged; optionally per-username counters once usernames exist |

## 4. Known gaps this design does **not** close (recorded, not hidden)

* **Global lockout is a denial-of-service.** Five wrong guesses lock every account for a
  minute (`fjcod/tests/auth-hardening.test.ts` asserts it). With username-first login this can
  become a per-username counter plus a much larger global budget.
* **No self-service password recovery.** Only an owner can reset a password (`setPassword`);
  the shop is expected to have the owner present. Adding recovery would need an out-of-band
  channel this offline app does not have — a product decision, not a code defect.
* **The session is memory-only by design** (`SESSION_KEY` is cleared on load,
  `authenticatedIdentity` binds role + salt + hash). That is correct for a single-terminal
  POS but means "remember me" cannot be added without a token design.
* **Nothing here is server-side authorization.** RLS in the Supabase deployment is a separate
  control; see the audit report for what is and is not proven about it.

## 5. Test matrix for the implementation

1. `login()` with a wrong username costs one KDF, not N (timing bound, not a stopwatch test).
2. A legacy hash verifies, then is replaced by an `argon2id$` string, and the old hash no
   longer verifies.
3. The Argon2id cost of a sign-in stays under 600 ms with 20 accounts (proves O(1)).
4. Identical error text and (within noise) identical timing for unknown-user vs wrong-password.
5. All six adversarial cases in `fjcod/tests/auth-hardening.test.ts` still pass after the
   migration — including the tampered-backup case, reworded for username-first login.
6. `migrate()` backfills usernames for a v1/v2 database and refuses to guess on a collision.
7. A hash string with altered parameters fails closed (no downgrade to `t=1`).

## 6. As built (round four)

| Design item | What landed | Test |
|---|---|---|
| Username-first sign-in | `login(username, password)`; `username` on `User`, unique, backfilled by `migrate()`, deduplicated on import | `keeps usernames unique when a tampered backup repeats one` |
| One KDF per attempt | unknown → `burnVerificationTime()`, known → one Argon2id verification | `spends the same work for an unknown username as for a real one` (measured: both > 40 ms, ratio < 3) |
| No enumeration | one message for unknown/wrong; the only distinct message is a lock the attacker caused | `answers an unknown username exactly like a wrong password` |
| Per-account budget | 5 failures → that account locked 5 min, others unaffected | `locks the attacked account without locking everybody else` |
| Global budget | 20 failures → 60 s (was 5, which let a stranger lock the whole shop) | `still throttles globally, well above the per-account budget` |
| Argon2id + PHC | `m=65536, t=3, p=1`, `$argon2id$v=19$…`, parameters asserted after sign-in | `upgrades a legacy SHA-256 hash to Argon2id…` |
| No downgrade | `ARGON2_FLOOR` refuses a hash edited to `m=8,t=1` | `refuses a hash whose parameters were edited below the floor` |
| Migration without lockout | legacy hash verifies, then is replaced in place; the password keeps working | `upgrades…` (session, salt and params checked) |
| Password reuse after migration | `assertPasswordUsable` had to become async — it was checking other accounts with the legacy verifier only, so reuse was silently allowed once an account was upgraded | `retires the previous password the moment it is changed` |

**Per-IP limiting is not implemented, and cannot be here.** fjcod is a local-first browser app with
no server: there is no client address to count. The per-account and global budgets are what can be
enforced on the device. A Supabase-hosted deployment would add rate limiting at the edge; that is
the same deployment where the RLS probes in `scripts/audit/rls_probe.sql` have to be run.

**KDF-cost DoS.** Each unknown-username attempt now burns one real Argon2id verification (274 ms).
That is the price of equal timing, and the budgets bound it: 20 attempts ⇒ ~5.5 s of CPU and then a
one-minute lock. A caller cannot make the app do unbounded work, because every attempt is counted
before the next verification starts.
