# github — IMSPSK Global Adapter

- Global capability id: `connector.github`
- Base connector: `github` (managed runtime, pinned reviewed revision `f4ccf5234b836177ada9b8050e58d02222990aeb16f247e76723b066c5e13176`)
- This adapter registers the base connector globally in IMSPSK without copying
  the managed-runtime base text. Amendments must declare `amends.connector:
  github` with a `reviewed_revision` equal to the hash above; mismatch = re-review.
- Credentials stay in the secure connection; never in chat/files/logs.
- Read-only status/read calls first. Writes, deploys, purchases and scope
  widening need separate explicit approval. A connected status does not prove
  write/deploy scope for a specific account, team, or project.
