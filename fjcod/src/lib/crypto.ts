/*
 * Password hashing.
 *
 * Two schemes live here on purpose:
 *   * Argon2id (hash-wasm, a ~40 KB WASM module) for anything created from now on;
 *   * the original 2000 × pure-JS SHA-256, kept **only** to verify hashes that already exist,
 *     so an existing shop can sign in and be upgraded on the spot instead of being locked out.
 *
 * The old scheme is not a fallback for anything created today — `hashPassword` is unused by the
 * sign-in and account paths, and `docs/AUTH_HARDENING_ARGO2ID.md` records the plan to delete it
 * once no legacy hash remains. WebAssembly does not need a secure context, so the plain-HTTP LAN
 * deployments that motivated the pure-JS SHA-256 keep working.
 */

const K = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]);

function sha256Bytes(msg: Uint8Array): Uint8Array {
  const h = new Uint32Array([
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
  ]);
  const bitLen = msg.length * 8;
  const padded = new Uint8Array(((msg.length + 9 + 63) >> 6) << 6);
  padded.set(msg);
  padded[msg.length] = 0x80;
  const dv = new DataView(padded.buffer);
  dv.setUint32(padded.length - 4, bitLen >>> 0);
  dv.setUint32(padded.length - 8, Math.floor(bitLen / 0x100000000));
  const w = new Uint32Array(64);
  for (let off = 0; off < padded.length; off += 64) {
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(off + i * 4);
    for (let i = 16; i < 64; i++) {
      const a = w[i - 15], b = w[i - 2];
      const s0 = ((a >>> 7) | (a << 25)) ^ ((a >>> 18) | (a << 14)) ^ (a >>> 3);
      const s1 = ((b >>> 17) | (b << 15)) ^ ((b >>> 19) | (b << 13)) ^ (b >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
    }
    let [a, b, c, d, e, f, g, hh] = h;
    for (let i = 0; i < 64; i++) {
      const S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      const ch = (e & f) ^ (~e & g);
      const t1 = (hh + S1 + ch + K[i] + w[i]) >>> 0;
      const S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      hh = g; g = f; f = e; e = (d + t1) >>> 0;
      d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0; h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
    h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0; h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
  }
  const out = new Uint8Array(32);
  const odv = new DataView(out.buffer);
  for (let i = 0; i < 8; i++) odv.setUint32(i * 4, h[i]);
  return out;
}

const toHex = (b: Uint8Array) => Array.from(b, (x) => x.toString(16).padStart(2, '0')).join('');

export function sha256Hex(text: string): string {
  return toHex(sha256Bytes(new TextEncoder().encode(text)));
}

const ITERATIONS = 2000;

/** Salted, iterated SHA-256 (key stretching). Deterministic and synchronous. */
export function hashPassword(password: string, salt: string): string {
  const enc = new TextEncoder();
  let digest = sha256Bytes(enc.encode(`${salt}:${password}`));
  const saltBytes = enc.encode(salt);
  const buf = new Uint8Array(32 + saltBytes.length);
  for (let i = 0; i < ITERATIONS; i++) {
    buf.set(digest, 0);
    buf.set(saltBytes, 32);
    digest = sha256Bytes(buf);
  }
  return toHex(digest);
}

/**
 * A salt has to be unpredictable, so it comes from a CSPRNG only.
 *
 * `crypto.getRandomValues` exists in every browser — plain-HTTP LAN pages included,
 * because only `crypto.subtle` needs a secure context — and in Node 19+. There is
 * therefore no environment worth a `Math.random()` fallback: that fallback would
 * hand out a 48-bit predictable salt while looking like it worked. Failing loudly is
 * the safe behaviour here; the caller can then refuse the operation instead of
 * silently storing weak credentials.
 */
export function randomSalt(): string {
  const webCrypto = globalThis.crypto;
  if (!webCrypto || typeof webCrypto.getRandomValues !== 'function') {
    throw new Error('No CSPRNG available: crypto.getRandomValues is required to generate a password salt.');
  }
  const bytes = new Uint8Array(16);
  webCrypto.getRandomValues(bytes);
  return toHex(bytes);
}

export function verifyPassword(password: string, salt: string, hash: string): boolean {
  const candidate = hashPassword(password, salt);
  // constant-time-ish comparison
  let diff = candidate.length ^ hash.length;
  for (let i = 0; i < Math.min(candidate.length, hash.length); i++) diff |= candidate.charCodeAt(i) ^ hash.charCodeAt(i);
  return diff === 0;
}

export function uid(prefix = ''): string {
  return prefix + randomSalt().slice(0, 12);
}

/* ------------------------------------------------------------------ */
/* Argon2id (PHC string)                                              */
/* ------------------------------------------------------------------ */

/** Measured on the audit machine: 274 ms per hash (median of 5 runs, hash-wasm WASM). */
export const ARGON2_PARAMS = { memorySize: 65536, iterations: 3, parallelism: 1 } as const;

/**
 * The weakest parameters this build will accept when *verifying* an existing hash. A hash that
 * claims `m=8, t=1` — an edited backup, or a future typo — fails closed instead of quietly
 * verifying under a trivial work factor.
 */
const ARGON2_FLOOR = { memorySize: 19456, iterations: 2 };

export type Phc = { memorySize: number; iterations: number; parallelism: number };

/** Accepts exactly what hash-wasm emits: `$argon2id$v=19$m=…,t=…,p=…$<salt-b64>$<hash-b64>`. */
export function parsePhc(encoded: string): Phc | null {
  const parts = encoded.split('$');
  if (parts.length !== 6 || parts[0] !== '' || parts[1] !== 'argon2id' || parts[2] !== 'v=19') return null;
  const params = Object.fromEntries(parts[3].split(',').map((chunk) => chunk.split('=')));
  const memorySize = Number(params.m);
  const iterations = Number(params.t);
  const parallelism = Number(params.p);
  if (![memorySize, iterations, parallelism].every(Number.isFinite)) return null;
  return { memorySize, iterations, parallelism };
}

export const isArgon2id = (encoded: string): boolean => encoded.startsWith('$argon2id$');

export function assertAcceptableParams(params: Phc): void {
  if (params.memorySize < ARGON2_FLOOR.memorySize || params.iterations < ARGON2_FLOOR.iterations) {
    throw new Error('Refusing an Argon2id hash below the minimum work factor.');
  }
}

/**
 * Hashes a password with Argon2id and returns the PHC string, which carries its own parameters —
 * so raising them later needs no schema migration, only a rehash.
 *
 * The salt is the existing 16-byte hex salt. It is stored inside the PHC string, and the hex text
 * is what gets hashed as bytes, so the encoding can never drift from the stored value.
 */
export async function hashPasswordStrong(password: string, saltHex: string): Promise<string> {
  const { argon2id } = await import('hash-wasm');
  return argon2id({
    password,
    salt: saltHex,
    parallelism: ARGON2_PARAMS.parallelism,
    iterations: ARGON2_PARAMS.iterations,
    memorySize: ARGON2_PARAMS.memorySize,
    hashLength: 32,
    outputType: 'encoded',
  });
}

export type VerifyResult = { ok: boolean; needsRehash: boolean };

/**
 * Verifies a password against either scheme.
 *
 * `needsRehash` is true for a legacy SHA-256 hash that verified: the caller must immediately
 * replace it with an Argon2id hash for the same password — that is what turns the migration into
 * an invisible upgrade instead of a forced reset for every existing user.
 */
export async function verifyPasswordAny(password: string, salt: string, stored: string): Promise<VerifyResult> {
  if (!isArgon2id(stored)) return { ok: verifyPassword(password, salt, stored), needsRehash: true };
  const params = parsePhc(stored);
  if (!params) return { ok: false, needsRehash: false };
  assertAcceptableParams(params); // throws: a downgraded hash must not verify at all
  const { argon2Verify } = await import('hash-wasm');
  return { ok: await argon2Verify({ password, hash: stored }), needsRehash: false };
}

/**
 * Spends one full Argon2id verification for an unknown username, so "no such account" and "wrong
 * password" cost the same. `fjcod/tests/auth-hardening.test.ts` measures the two paths instead of
 * trusting this comment.
 */
export async function burnVerificationTime(): Promise<void> {
  await hashPasswordStrong('timing-equalizer', '00000000000000000000000000000000');
}
