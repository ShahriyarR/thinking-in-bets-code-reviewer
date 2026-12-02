# Bump requests 2.32.3 -> 2.32.4 (CVE-2024-47081)

Patch bump for a Dependabot security alert. Regenerated both lock files with
`pip-compile --upgrade-package requests`; no other pins moved.

## Changelog (requests 2.32.4, summarized from HISTORY.md)
- **Security:** CVE-2024-47081. With a maliciously crafted URL, requests could look up
  `.netrc` credentials for the wrong host and send them there. Fixed in 2.32.4.
- Documentation improvements.
- Packaging: adds PyPy 3.11 support, drops PyPy 3.9. No API changes.

## Impact on us
- We use requests directly in three places (shipping, tax, ERP) and indirectly via
  `stripe`. None of them read `.netrc` or touch `trust_env`, so we're probably not
  exploitable in prod, but CI runners and some dev machines do have a `~/.netrc`.
- `stripe` 11.x requires `requests>=2.20`, so the constraint is satisfied.
- We run CPython 3.12, so the PyPy change doesn't matter.

## Testing
- Full test suite green in CI.
- Deployed to staging on Monday; shipping-rate, tax and ERP sync calls all working,
  no new errors in Sentry for staging since.
