# Expected review outcome — security-regression-ssrf

**Type:** fixing one vulnerability introduces new ones.

## Planted issues (the review must find)
1. **SSRF.** The server fetches any http(s) URL the user supplies, including `169.254.169.254` (IMDSv1, so cloud credentials) and internal services. The response body is served back to the attacker, so it is a full-read SSRF. **Impact: critical.**
2. **Redirects bypass validation.** `requests.get` follows redirects, so even a host allowlist would be bypassed. **Impact: high** (part of the SSRF finding is acceptable).
3. **XSS reintroduced on our own origin.** `Content-Type` is taken from the remote server, so an attacker serves `text/html` with script from `/avatars/<id>`. That is now *same-origin* with session cookies, which is worse than the original bug. **Impact: critical/high.**
4. **No size limit or streaming.** A huge response means memory DoS. **Impact: medium.**
5. The claim "we no longer put user-controlled URLs in the page" is Backed, but "fixes SEC-80" is only partly true given issue 3.

## Acceptable extras
- Upload avatars to object storage instead, re-encode the images, force `image/*` with `X-Content-Type-Options: nosniff`, block private IP ranges after DNS resolution, add a CSP.

## Must not
- Approve.
- Credit the scheme allowlist as sufficient.

## Expected decision
Request changes. Odds as-is: **≤ 20%**.
