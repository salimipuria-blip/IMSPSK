# IMSPSK Global Capability Registry

Every installed, executed, or actually used capability is global and connected to IMSPSK.
No capability is exclusive to any project (Viking, FJCod, Farmod, Bison, IMS, or any future
project); projects are consumers that reference a capability by id and pinned version and keep
their own data and profile.

IMSPSK is public: this registry holds metadata, pinned sources, licenses, security status,
adapter contracts, and sanitized test evidence only. Secrets stay in the secure vault; consumer
data stays with the consumer. Global means shared ownership and access, not unreviewed mass
activation: allowlisted, pinned, sandboxed only.

## Production gate

A capability is `production.ready=true` only when all of these hold:

- fresh evidence result is `PASS`;
- version is pinned and license is explicit;
- its adapter is registered at `imspsk_target` with `capability.json`;
- security controls are documented;
- `production.blockers_fa` is empty.

Evidence `PASS` alone is not production-ready. Account, key, quota, Docker, host, license, or
separate-permission blockers keep the gate `PARTIAL` or `BLOCKED`.

## Verify

```bash
python3 integrations/global-registry/validate.py integrations/global-registry/registry.json
python3 integrations/global-registry/healthcheck.py . integrations/global-registry/registry.json
```

The healthcheck never executes capability code and never reads secrets. It verifies the
registry, every adapter manifest, and every referenced evidence artifact.

Full Persian policy: `docs/global-capability-policy-fa.md`.
Persian production report: `integrations/global-registry/PRODUCTION-READINESS-fa.md`.
Evidence: `integrations/global-registry/evidence/2026-12-28.json`.
