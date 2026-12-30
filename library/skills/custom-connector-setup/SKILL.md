---
name: custom-connector-setup
description: اتصال سرویس بدون کانکتور آماده از راه API یا MCP با اعتبارنامه در مسیر امن — وقتی کاربر وصل‌کردن سرویس تازه به Muse می‌خواهد.
---

# Custom Connector Setup — IMSPSK Global Adapter

- Global capability id: `skill.custom-connector-setup`
- Base skill: `custom_connector_setup` (managed runtime, pinned reviewed revision
  `b0c54815a340a99e8eb59eaa7b5133f94ca28272199f4d0e9cffa5186e068fa7`)
- This adapter registers the base skill globally in IMSPSK. It does not copy or
  redistribute the managed-runtime base text; consumers resolve the base skill
  by name + pinned revision in their runtime.

## Dependency contract

- Amendments (e.g. `skill.custom-connector-website-signin`) must declare
  `amends.skill: custom_connector_setup` and a `reviewed_revision` equal to the
  current base revision hash. A mismatch means re-review before use.
- Credentials only through the secure connection flow; never in chat, files,
  arguments, environment variables, or logs. Helpers attach a surrogate that
  the runtime swaps only on approved requests to registered HTTPS hosts.
- A service with only website sign-in is a browser task, not a custom connector.
- Payment-account / stored-balance wallet custom access is out of scope.
- Verify with a read-only or smallest-scope call first; a submitted form or a
  waiting verification step is pending, not connected.
