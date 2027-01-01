# cloudflare — IMSPSK Global Adapter

- Global capability id: `connector.cloudflare`
- Base connector: `cloudflare` (managed runtime, pinned reviewed revision `ec57abacaf9ea9c5bc7c00d6f4b5348fc514e51d8f7b730dca4880093848682c`)
- This adapter registers the base connector globally in IMSPSK without copying
  the managed-runtime base text. Amendments must declare `amends.connector:
  cloudflare` with a `reviewed_revision` equal to the hash above; mismatch = re-review.
- Credentials stay in the secure connection; never in chat/files/logs.
- Read-only status/read calls first. Writes, deploys, purchases and scope
  widening need separate explicit approval. A connected status does not prove
  write/deploy scope for a specific account, team, or project.
