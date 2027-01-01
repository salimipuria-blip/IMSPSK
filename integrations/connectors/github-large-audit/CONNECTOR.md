# GitHub Large Audit Amendment

- This amendment adds one warning and one skill link to the GitHub connector. It changes no GitHub operation.

- Budget GitHub calls before auditing many repositories. Repeated per file reads exhaust the rate limit partway through and leave the audit incomplete, so inventory once, reuse cached trees, and report anything the limit prevented checking as unknown rather than absent.

## Related skills

- [Large Item by Item Audit](managed-runtime) for auditing many repositories, skills, or starred projects one by one with a Pareto shortlist.

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
