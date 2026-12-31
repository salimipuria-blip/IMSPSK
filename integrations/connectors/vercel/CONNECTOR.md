# vercel — IMSPSK Global Adapter

- Global capability id: `connector.vercel`
- Base connector: `vercel` (managed runtime, pinned reviewed revision `3c4033406cfb418474962703e98848a56f72eceeca48b7de2bbca63546e1ba02`)
- This adapter registers the base connector globally in IMSPSK without copying
  the managed-runtime base text. Amendments must declare `amends.connector:
  vercel` with a `reviewed_revision` equal to the hash above; mismatch = re-review.
- Credentials stay in the secure connection; never in chat/files/logs.
- Read-only status/read calls first. Writes, deploys, purchases and scope
  widening need separate explicit approval. A connected status does not prove
  write/deploy scope for a specific account, team, or project.
