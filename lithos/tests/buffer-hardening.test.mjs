/*
 * Adversarial checks on the Buffer sync: what the endpoint must do when the outside world
 * misbehaves. Nothing here needs a live Buffer token — the point is that every failure path
 * fails *closed*: no snapshot written, the error recorded, and a status the dashboard can show.
 *
 * `docs/SECURITY_VENDORED_ADVISORIES.md` is unrelated to this file; the live-response question is
 * tracked separately by `scripts/audit/buffer_probe.mjs` and the `BUFFER_SHAPE_UNVERIFIED` marker
 * in `api/buffer-sync.js`, which stays until someone with a real token confirms the shape.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import handler from '../api/buffer-sync.js';

const res = () => ({ statusCode: 0, body: null, status(n) { this.statusCode = n; return this }, json(v) { this.body = v; return this } });
const post = () => ({ method: 'POST', headers: { authorization: 'Bearer session' } });

function fetchStub(calls, overrides = {}) {
  return async (url, options = {}) => {
    calls.push({ url, body: options.body ? JSON.parse(options.body) : null });
    if (overrides[url]) return overrides[url]();
    if (url.endsWith('/auth/v1/user')) return new Response(JSON.stringify({ id: 'u1', email: 'owner@lithos.test' }), { status: 200 });
    if (url === 'https://api.buffer.com') return new Response(JSON.stringify({ data: { account: { channels: [{ id: 'c1', name: 'ig', metrics: [{ type: 'followers', value: '10' }] }] } } }), { status: 200 });
    if (url.includes('/rest/v1/rpc/')) return new Response('7', { status: 200 });
    throw new Error('unexpected fetch ' + url);
  };
}

const setup = (t, overrides) => {
  const calls = [];
  t.mock.method(globalThis, 'fetch', fetchStub(calls, overrides));
  process.env.LITHOS_OWNER_EMAILS = 'owner@lithos.test';
  process.env.BUFFER_API_KEY = 'buffer-test';
  t.after(() => { delete process.env.BUFFER_API_KEY; delete process.env.LITHOS_OWNER_EMAILS });
  return calls;
};

const rpcNames = (calls) => calls.filter((c) => c.url.includes('/rpc/')).map((c) => c.url.split('/rpc/')[1]);

test('a GraphQL errors[] response is a failure, not a snapshot', async (t) => {
  const calls = setup(t, {
    'https://api.buffer.com': () => new Response(JSON.stringify({ errors: [{ message: 'invalid token' }] }), { status: 200 }),
  });
  const r = res();
  await handler(post(), r);
  assert.equal(r.statusCode, 502);
  assert.match(r.body.error, /invalid token/);
  assert.deepEqual(rpcNames(calls), ['lithos_set_buffer_sync_state'], 'only the error RPC may run');
  assert.equal(calls.find((c) => c.url.includes('lithos_set_buffer_sync_state')).body.p_status, 'error');
});

test('a network failure reaching Buffer records the error and writes nothing', async (t) => {
  const calls = setup(t, { 'https://api.buffer.com': () => { throw new Error('ECONNREFUSED'); } });
  const r = res();
  await handler(post(), r);
  assert.equal(r.statusCode, 502);
  assert.deepEqual(rpcNames(calls), ['lithos_set_buffer_sync_state']);
});

test('a non-JSON body is treated as an unverified shape, never as zero metrics', async (t) => {
  const calls = setup(t, { 'https://api.buffer.com': () => new Response('<html>gateway</html>', { status: 200 }) });
  const r = res();
  await handler(post(), r);
  assert.equal(r.statusCode, 502);
  assert.equal(r.body.code, 'BUFFER_SHAPE_UNVERIFIED');
  assert.deepEqual(rpcNames(calls), ['lithos_set_buffer_sync_state']);
});

test('an empty channel list is refused instead of storing zeros as "connected"', async (t) => {
  const calls = setup(t, {
    'https://api.buffer.com': () => new Response(JSON.stringify({ data: { account: { channels: [] } } }), { status: 200 }),
  });
  const r = res();
  await handler(post(), r);
  assert.equal(r.statusCode, 502);
  assert.equal(r.body.code, 'BUFFER_SHAPE_UNVERIFIED');
  assert.equal(r.body.received.channels, 0);
  assert.deepEqual(rpcNames(calls), ['lithos_set_buffer_sync_state']);
});

test('an unparseable metric value must not become null in a count column', async (t) => {
  // `Number('n/a')` is NaN and `JSON.stringify(NaN)` is `null`, which the integer column rejects.
  // A rejected insert would surface as a generic 502 after a successful-looking sync, so the
  // endpoint has to refuse the payload itself.
  const calls = setup(t, {
    'https://api.buffer.com': () => new Response(JSON.stringify({
      data: { account: { channels: [{ id: 'c1', name: 'ig', metrics: [{ type: 'followers', value: 'n/a' }, { type: 'reach', value: 12 }] }] } },
    }), { status: 200 }),
  });
  const r = res();
  await handler(post(), r);
  assert.deepEqual(rpcNames(calls), ['lithos_set_buffer_sync_state'],
    'an unparseable metric must be recorded as an error, not persisted');
  assert.equal(r.statusCode, 502);
  assert.equal(r.body.code, 'BUFFER_METRIC_UNPARSEABLE');
  assert.deepEqual(r.body.fields, ['followers']);
});

test('only a reported followers metric claims follower support', async (t) => {
  const calls = setup(t, {
    'https://api.buffer.com': () => new Response(JSON.stringify({
      data: { account: { channels: [{ id: 'c1', name: 'ig', metrics: [{ type: 'reach', value: 5 }] }] } },
    }), { status: 200 }),
  });
  const r = res();
  await handler(post(), r);
  assert.equal(r.statusCode, 200);
  const payload = calls.find((c) => c.url.endsWith('lithos_ingest_buffer_snapshot')).body.p_payload;
  assert.equal(payload.followers_supported, false);
  assert.equal(payload.followers, 0);
  assert.equal(payload.reach, 5);
});

test('an unset owner allowlist blocks before Buffer is ever called', async (t) => {
  const calls = setup(t, {});
  delete process.env.LITHOS_OWNER_EMAILS;
  const r = res();
  await handler(post(), r);
  assert.equal(r.statusCode, 403);
  assert.equal(calls.some((c) => c.url === 'https://api.buffer.com'), false, 'quota must not be spent');
});
