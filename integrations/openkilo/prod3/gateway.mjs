// گیت‌وی سخت‌سازی‌شده چندارائه‌دهنده برای مدل‌های رایگان (openkilo/openclaude)
// پین openkilo: c665a59cdd57bab0187a5093484ae35ed5849912 (1.0.0, MIT, بدون تگ؛ SHA پین از تگ قوی‌تر است)
// کنترل‌ها: نگهبان راز (رد پرامپت حساس پیش از ارسال)، سقف نرخ محلی، هم‌زمانی،
// قطع‌کن مدار به‌ازای هر ارائه‌دهنده، fallback بین مدل و بین ارائه‌دهنده،
// retry با backoff و Retry-After، timeout، کش کهنه فهرست مدل.
// داده حساس هرگز به ارائه‌دهنده رایگان نمی‌رود؛ سهمیه/SLA بالادستی تضمین نمی‌شود.
import fs from 'node:fs/promises';

export const OPENKILO_PIN = 'c665a59cdd57bab0187a5093484ae35ed5849912'; // pragma: allowlist secret // gitleaks:allow — upstream commit pin, not a secret

const SECRET_PATTERNS = [
  /-----BEGIN [A-Z ]*PRIVATE KEY-----/,
  /\bsk-[A-Za-z0-9_-]{16,}\b/,
  /\bghp_[A-Za-z0-9]{20,}\b/,
  /\bgithub_pat_[A-Za-z0-9_]{20,}\b/,
  /\bAKIA[0-9A-Z]{16}\b/,
  /\bBearer\s+[A-Za-z0-9._-]{16,}\b/,
  /\b(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S{6,}/i,
];
export function assertNoSecrets(messages) {
  const text = messages.map(m => String(m.content ?? '')).join('\n');
  for (const re of SECRET_PATTERNS) {
    if (re.test(text)) throw Object.assign(new Error('secret-like content refused before upstream send'), { code: 'SECRET_REFUSED' });
  }
}

export class RateLimiter {
  constructor({ perMinute = 10, concurrency = 2 } = {}) {
    this.perMinute = perMinute; this.concurrency = concurrency;
    this.window = []; this.active = 0; this.queue = [];
  }
  async run(fn) {
    const now = Date.now();
    this.window = this.window.filter(t => now - t < 60000);
    if (this.window.length >= this.perMinute) {
      const wait = 60000 - (now - this.window[0]);
      throw Object.assign(new Error(`local rate limit ${this.perMinute}/min`), { code: 'LOCAL_RATE_LIMIT', retryAfterMs: wait });
    }
    if (this.active >= this.concurrency) await new Promise(r => this.queue.push(r));
    this.active++; this.window.push(Date.now());
    try { return await fn(); }
    finally { this.active--; const n = this.queue.shift(); if (n) n(); }
  }
}

export class CircuitBreaker {
  constructor({ threshold = 3, cooldownMs = 30000, now = () => Date.now() } = {}) {
    this.threshold = threshold; this.cooldownMs = cooldownMs; this.now = now;
    this.failures = 0; this.openedAt = null;
  }
  get state() {
    if (this.openedAt === null) return 'closed';
    return this.now() - this.openedAt >= this.cooldownMs ? 'half-open' : 'open';
  }
  allow() { return this.state !== 'open'; }
  success() { this.failures = 0; this.openedAt = null; }
  failure() {
    this.failures++;
    if (this.failures >= this.threshold) this.openedAt = this.now();
  }
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

export async function fetchWithRetry(url, opts = {}, { retries = 1, timeoutMs = 30000, fetchImpl = fetch } = {}) {
  let last;
  for (let i = 0; i <= retries; i++) {
    try {
      const res = await fetchImpl(url, { ...opts, signal: AbortSignal.timeout(timeoutMs) });
      if ((res.status === 429 || res.status >= 500) && i < retries) {
        const ra = Number(res.headers?.get?.('retry-after')) || 0;
        await sleep(Math.min(ra ? ra * 1000 : 400 * 2 ** i, 5000));
        last = res; continue;
      }
      return res;
    } catch (e) { last = e; if (i < retries) await sleep(400 * 2 ** i); }
  }
  if (last && typeof last.status === 'number') return last;
  throw last;
}

// providers: [{name, base, models:[...], breaker?}] — authHeader فقط placeholder عمومی anonymous است، راز نیست.
export async function chatMultiProvider(providers, messages, { limiter = new RateLimiter(), fetchImpl = fetch, maxTokens = 64 } = {}) {
  assertNoSecrets(messages);
  const errors = [];
  for (const p of providers) {
    p.breaker ??= new CircuitBreaker();
    if (!p.breaker.allow()) { errors.push(`${p.name}:circuit-open`); continue; }
    for (const model of p.models) {
      try {
        const res = await limiter.run(() => fetchWithRetry(`${p.base}/chat/completions`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: 'Bearer anonymous' },
          body: JSON.stringify({ model, messages, max_tokens: maxTokens }),
        }, { fetchImpl, retries: 1 }));
        if (!res.ok) { errors.push(`${p.name}/${model}:HTTP${res.status}`); p.breaker.failure(); continue; }
        const j = await res.json();
        const text = j.choices?.[0]?.message?.content ?? '';
        if (!text) { errors.push(`${p.name}/${model}:empty`); p.breaker.failure(); continue; }
        p.breaker.success();
        return { provider: p.name, model, text, cost: j.usage?.cost ?? null, errors };
      } catch (e) {
        if (e.code === 'LOCAL_RATE_LIMIT' || e.code === 'SECRET_REFUSED') throw e;
        errors.push(`${p.name}/${model}:${e.code || e.name || 'error'}`);
        p.breaker.failure();
      }
    }
  }
  throw Object.assign(new Error('all providers/models failed: ' + errors.join(', ')), { code: 'ALL_FAILED', errors });
}

export async function listFreeModels(base, { cacheFile, fetchImpl = fetch } = {}) {
  try {
    const res = await fetchWithRetry(`${base}/models`, {}, { fetchImpl });
    if (!res.ok) throw new Error('models HTTP ' + res.status);
    const data = await res.json();
    const free = (data.data || []).filter(m => m.pricing && parseFloat(m.pricing.prompt) === 0 && parseFloat(m.pricing.completion) === 0).map(m => m.id);
    if (cacheFile) await fs.writeFile(cacheFile, JSON.stringify({ ts: Date.now(), free }));
    return { free, source: 'live', total: (data.data || []).length };
  } catch (e) {
    if (cacheFile) {
      try { const c = JSON.parse(await fs.readFile(cacheFile, 'utf8')); return { free: c.free, source: 'stale-cache', total: null }; } catch {}
    }
    throw e;
  }
}
