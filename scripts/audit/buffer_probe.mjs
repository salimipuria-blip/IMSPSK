#!/usr/bin/env node
/*
 * Live Buffer probe — closes the `BUFFER_SHAPE_UNVERIFIED` marker in
 * `lithos/api/buffer-sync.js`, which stays in place until someone runs this with a real token.
 *
 * It exists because the audit cannot honestly claim the Buffer contract is verified: this
 * sandbox has no `BUFFER_API_KEY` and no outbound network to api.buffer.com. What is verified in
 * the repo is the *failure* side (`lithos/tests/buffer-hardening.test.mjs`: errors[], network
 * failure, non-JSON, empty channels and unparseable metrics all fail closed, nothing is stored).
 *
 * Usage — run this where the key lives (from the Lithos env, never committed):
 *
 *     BUFFER_API_KEY=… node scripts/audit/buffer_probe.mjs
 *     BUFFER_API_KEY=… BUFFER_API_URL=https://api.buffer.com node scripts/audit/buffer_probe.mjs
 *
 * Exit codes: 0 the response shape matches what buffer-sync.js parses;
 *             1 the shape differs (prints the actual field names — that is the finding);
 *             2 no key configured (nothing was probed; this is not a pass).
 */

const KEY = process.env.BUFFER_API_KEY;
const URL_ = process.env.BUFFER_API_URL || 'https://api.buffer.com';
const QUERY = 'query { account { channels { id name metrics { type value } } } }';
const WANTED = ['followers', 'reach', 'impressions', 'saves', 'shares', 'comments'];

if (!KEY) {
  console.error('buffer probe: BUFFER_API_KEY is not set — nothing probed (exit 2, not a pass)');
  process.exit(2);
}

const fail = (message, detail) => {
  console.error(`buffer probe: ${message}`);
  if (detail !== undefined) console.error(JSON.stringify(detail, null, 2));
  process.exit(1);
};

let response;
try {
  response = await fetch(URL_, {
    method: 'POST',
    signal: AbortSignal.timeout(10_000),
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${KEY}` },
    body: JSON.stringify({ query: QUERY }),
  });
} catch (error) {
  fail(`could not reach ${URL_}: ${error.message}`);
}

const status = response.status;
const text = await response.text();
let body;
try {
  body = JSON.parse(text);
} catch {
  fail(`${URL_} returned ${status} with a non-JSON body (first 160 bytes below)`, text.slice(0, 160));
}

if (!response.ok) fail(`${URL_} answered ${status}`, body);
if (Array.isArray(body.errors) && body.errors.length) {
  fail('GraphQL answered with errors[] — buffer-sync.js treats this as a failure', body.errors);
}

const channels = body?.data?.account?.channels;
if (!Array.isArray(channels) || channels.length === 0) {
  fail('no `data.account.channels[]` — the query or the token scope is wrong', body);
}

const channel = channels[0];
const metrics = Array.isArray(channel.metrics) ? channel.metrics : [];
const types = metrics.map((metric) => metric?.type);
const nonNumeric = metrics
  .filter((metric) => metric?.value != null && !Number.isFinite(Number(metric.value)))
  .map((metric) => `${metric.type}=${JSON.stringify(metric.value)}`);

console.log(`buffer probe: ${URL_} answered ${status}`);
console.log(`  channels: ${channels.length}`);
console.log(`  first channel: id=${channel.id ?? '(missing)'} name=${channel.name ?? '(missing)'}`);
console.log(`  metric types: ${types.length ? types.join(', ') : '(none)'}`);

const missing = WANTED.filter((type) => !types.includes(type));
if (missing.length) console.log(`  not reported: ${missing.join(', ')} (buffer-sync.js stores 0 and sets followers_supported=false)`);
if (nonNumeric.length) fail('reported but non-numeric — the endpoint now refuses these', nonNumeric);
if (!channel.id || !metrics.length) fail('channel id or metrics missing; buffer-sync.js would answer 502');

console.log('buffer probe: shape matches what lithos/api/buffer-sync.js parses.');
console.log('  Remove the BUFFER_SHAPE_UNVERIFIED marker and the TODO(verify) comment in the same commit.');
