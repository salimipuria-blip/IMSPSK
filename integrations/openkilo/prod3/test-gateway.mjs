// تست گیت‌وی: mock چندارائه‌دهنده + نگهبان راز + سقف نرخ + قطع‌کن مدار + زنده Kilo (هزینه صفر)
import { chatMultiProvider, listFreeModels, RateLimiter, CircuitBreaker, assertNoSecrets } from './gateway.mjs';
import assert from 'node:assert';
import fs from 'node:fs';

const okRes = (text) => ({ ok: true, status: 200, headers: { get: () => null },
  json: async () => ({ choices: [{ message: { content: text } }], usage: { cost: 0 } }) });
const errRes = (s) => ({ ok: false, status: s, headers: { get: () => '0' }, json: async () => ({}) });

// ۱) fallback بین ارائه‌دهنده: اولی 429، دومی OK
let calls = [];
const mock = async (url) => { calls.push(url); return url.includes('p1') ? errRes(429) : okRes('OK'); };
let r = await chatMultiProvider(
  [{ name: 'p1', base: 'https://p1/chat', models: ['m1'] }, { name: 'p2', base: 'https://p2/chat', models: ['m2'] }],
  [{ role: 'user', content: 'say OK' }], { fetchImpl: mock, limiter: new RateLimiter({ perMinute: 50 }) });
assert.equal(r.text, 'OK'); assert.equal(r.provider, 'p2');
console.log('mock-cross-provider-fallback:OK errors=' + r.errors.join(','));

// ۲) نگهبان راز: پرامپت حساس پیش از هر ارسال رد می‌شود و هیچ fetchای رخ نمی‌دهد
calls = [];
await assert.rejects(
  chatMultiProvider([{ name: 'p1', base: 'https://p1/chat', models: ['m1'] }],
    [{ role: 'user', content: 'key is sk-" + "x" * 24 + "' }], { fetchImpl: mock }),
  e => e.code === 'SECRET_REFUSED');
assert.equal(calls.length, 0);
assert.throws(() => assertNoSecrets([{ content: 'password=hunter2hunter' }]), e => e.code === 'SECRET_REFUSED');
console.log('secret-guard:OK (0 upstream calls)');

// ۳) سقف نرخ محلی
const lim = new RateLimiter({ perMinute: 2, concurrency: 5 });
await lim.run(async () => 1); await lim.run(async () => 1);
await assert.rejects(lim.run(async () => 1), e => e.code === 'LOCAL_RATE_LIMIT');
console.log('local-rate-limit:OK');

// ۴) قطع‌کن مدار: پس از ۳ شکست باز، پس از cooldown نیم‌باز
let t = 1000;
const cb = new CircuitBreaker({ threshold: 3, cooldownMs: 30000, now: () => t });
cb.failure(); cb.failure(); assert.equal(cb.state, 'closed');
cb.failure(); assert.equal(cb.state, 'open'); assert.equal(cb.allow(), false);
t += 30001; assert.equal(cb.state, 'half-open'); assert.equal(cb.allow(), true);
cb.success(); assert.equal(cb.state, 'closed');
console.log('circuit-breaker:OK');

// ۵) کش کهنه فهرست مدل وقتی گیت‌وی قطع است
fs.writeFileSync(new URL('./work/models-cache.json', import.meta.url), JSON.stringify({ ts: 1, free: ['a:free', 'b:free'] }));
const stale = await listFreeModels('https://down.invalid', {
  cacheFile: new URL('./work/models-cache.json', import.meta.url).pathname,
  fetchImpl: async () => { throw new Error('down'); } });
assert.equal(stale.source, 'stale-cache'); assert.equal(stale.free.length, 2);
console.log('stale-cache:OK');

// ۶) زنده Kilo بدون کلید، هزینه صفر
const live = await listFreeModels('https://api.kilo.ai/api/openrouter', {
  cacheFile: new URL('./work/kilo-models.json', import.meta.url).pathname });
console.log(`live-models: total=${live.total} free=${live.free.length} source=${live.source}`);
assert.ok(live.free.length > 0);
const chat = await chatMultiProvider(
  [{ name: 'kilo', base: 'https://api.kilo.ai/api/openrouter', models: ['kilo-auto/free', ...live.free.slice(0, 2)] }],
  [{ role: 'user', content: 'Reply with exactly: OK' }],
  { limiter: new RateLimiter({ perMinute: 10 }), maxTokens: 64 });
console.log(`live-chat: provider=${chat.provider} model=${chat.model} text=${JSON.stringify(chat.text.slice(0, 40))} cost=${chat.cost}`);
assert.ok(chat.text.length > 0);
assert.ok(chat.cost === 0 || chat.cost === null);
console.log('ALL-GATEWAY-TESTS:PASS');
