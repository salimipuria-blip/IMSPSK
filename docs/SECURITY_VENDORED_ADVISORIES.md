# Vendored skill advisories — reviewed inventory (2027-01-01)

The repository carries **478 Dependabot alerts**. They do not describe 478 exploitable
paths: every one resolves to a manifest inside a *vendored third-party skill*
(`library/github-skills/**` and its byte-identical mirror under
`plugins/mega-skills-router/skills/**`). This document replaces the alert count with the
thing that can actually be reviewed: **3 lockfiles, 9 vulnerable packages, 15 unique
advisories**, each with a reachability verdict.

Regenerate the machine snapshot with:

```bash
python3 scripts/audit/vendored_advisories.py           # table
python3 scripts/audit/vendored_advisories.py --check   # what CI runs
python3 scripts/audit/vendored_advisories.py --write   # after a reviewed change
```

Snapshot: `docs/audit/vendored-advisories.json`.

## What is and is not exposed

| Question | Answer | Proof |
|---|---|---|
| Does any pipeline install these manifests? | **No** | `scripts/audit/vendored_manifest_inventory.py` → `install_sites: []` |
| Do any lockfiles get `npm ci`'d in CI? | **No** — only the six first-party apps are | `test_every_lockfile_is_actually_audited_by_ci` |
| Does any `SKILL.md` in these skills tell a reader to `npm install`? | **No** | `grep -rn "npm install\|npm ci\|yarn add"` over the three `SKILL.md` files returned nothing |
| Is the sample server started by anything here? | **No** — nothing in the repo runs it | it ships as reference material for the skill |
| Is the code reachable from the shipped applications? | **No** — nothing under `library/` or `plugins/` is imported by `psk`, `fjcod`, `lithos`, `hermes`, `viking-team` or `orchestrator` | first-party import graph, plus the router skill being documentation-only |

So the exposure is **inventory**, not execution: a user who copies a sample, or a future
contributor who wires one of these skills into a job, inherits the advisories. That is
exactly what the two gates now prevent from happening silently.

## The nine rows

Severity is npm's; "reachable" means reachable *as this repository uses the code today*.

| # | Package | Installed | Fixed | Severity | Advisories | Where | Reachable here? |
|---|---|---|---|---|---|---|---|
| 1 | `proxy-addr` | 2.0.7 | 2.0.8 | **critical** | GHSA-jqcg-44mw-7w3h — IPv4-mapped IPv6 bypasses `trust` subnet checks | whatsapp boilerplate (transitive via express) | **No.** `trust proxy` is never set (`grep -rn "trust proxy" …/src` → nothing), so Express keeps its default `false` and `proxy-addr` is not consulted for client-IP trust. Becomes live only if someone deploys the sample *and* enables `trust proxy`. |
| 2 | `axios` | 1.20.0 | 1.22.0 | high | GHSA-6746-99mh-37fc (prototype-polluted unsubscribe → uncaught exception), GHSA-26pv-57r2-4g6r (`allowAbsoluteUrls` bypass with a slash-only baseURL) | whatsapp boilerplate | **No.** The sample posts to one fixed Graph API URL and never passes `allowAbsoluteUrls: false`; both advisories need attacker-influenced request config. |
| 3 | `body-parser` | 1.20.6 | 1.20.9 | high | GHSA-27r3-jxmh-p828 — DoS via trailing bytes after a compressed body | whatsapp boilerplate | **No, and this is the one that would matter if it were deployed**: any unauthenticated `POST` with `Content-Encoding: gzip` plus trailing garbage. The sample is not deployed here. |
| 4 | `follow-redirects` | 1.16.0 | ≥1.16.2 | high | GHSA-q3jh-wrc6-jgq8, GHSA-8r9p-f939-6h3c, GHSA-mrwp-f3q8-3g9p — credential headers can survive a cross-origin redirect | whatsapp boilerplate (axios' transport) | **No.** Only exploitable when the remote endpoint redirects; the Graph API endpoint is fixed and the sample sends its bearer token there only. |
| 5 | `parse5` | 7.3.0 | 8.1.1 | high | GHSA-wp8c-jm64-5g84 — DoS through incorrect low-surrogate pairing | `archify` (**devDependency**) | **No.** Build-time HTML parsing of the author's own output; not shipped, never given third-party HTML. |
| 6 | `express` | 4.22.2 | 4.22.3 | moderate | *(no advisory of its own — flagged transitively via `qs`)* | whatsapp boilerplate | **No.** Tracked because `qs` is. |
| 7 | `fast-uri` | 3.1.7 | 3.1.9 | moderate | GHSA-hrr3-gc8f-f4qj, GHSA-w74x-v6f9-j3xg, GHSA-xhq7-xmqj-769h, GHSA-wjr9-j795-jxcr, GHSA-333x-w4r6-6crp — host/scheme confusion in URI normalisation | `archify` (**devDependency**, via `ajv`) | **No.** JSON-schema `$id` resolution over schemas the skill ships; no untrusted URIs. |
| 8 | `qs` | 6.16.0 | 6.16.1 | moderate | GHSA-6pq8-jhm2-2vcw — `qs.stringify` throws on array elements with a non-callable `toString` | whatsapp boilerplate (transitive) | **No.** The advisory is in *serialisation*; the server-side parsing path the sample uses is unaffected. |
| 9 | `yaml` | 2.8.2 | 2.8.3 | moderate | GHSA-48c2-rrv3-qjmp — stack overflow on deeply nested collections | `baoyu-format-markdown/scripts` | **Only** if a user runs that helper on a hostile YAML file. DoS of a local CLI, no data exposure. |

## Why the lockfiles are not patched in place

`npm audit fix` would clear all nine (every row reports `fixAvailable`). It is deliberately
**not** run, because these trees are pinned snapshots of upstream repositories and
`scripts/audit/skill_provenance.py` records a SHA-256 over every file of each skill. Editing
a lockfile inside the snapshot would make the provenance manifest claim that patched
content is what upstream published — trading a documented inventory risk for a false
provenance record, which is worse and harder to detect later.

The mitigation that does not lie is the pair of gates:

* `vendored_manifest_inventory.py` — nothing in the repo may install these trees
  (`install_sites: []`, asserted by `VendoredSkillSupplyChain`);
* `vendored_advisories.py --check` — the finding set is frozen; a **new** advisory (for
  example a re-vendored skill dragging in a fresh critical) fails CI until it is reviewed
  and the snapshot plus this table are updated.

## If you copy one of these samples

The WhatsApp Cloud API boilerplate is reference material, not a deployed service. Anyone
adopting it should run, in that directory:

```bash
npm audit fix           # proxy-addr 2.0.8, axios 1.22.x, body-parser 1.20.9, qs 6.16.1, express 4.22.3
npm audit --audit-level=low   # expect 0
```

and must not set `app.set('trust proxy', …)` to a range it does not control.

## Open decision (recorded, not hidden)

Zero critical advisories is only reachable by removing the unreferenced boilerplate asset
(`library/github-skills/whatsapp-cloud-api/assets/boilerplate/**` and its mirror), which
would drift that skill's provenance hash, or by dropping the `whatsapp-cloud-api` skill
entirely — it *is* registered (`INDEX.json`, `PROVENANCE.json`, `mobile/skills-index.json`,
router `triggers.json`), so that is a product decision, not an audit one. Until then the
critical row above stands with its reachability verdict: present in the tree, not
executable from it.
