# Remove NEW_CHECKOUT_ENABLED flag (rollout finished)

## Why
The new checkout has been at 100% of traffic since 2026-09-20 (70 days). The old path
is untested in production and doubles the checkout code we maintain.

## What
- Removes the `NEW_CHECKOUT_ENABLED` setting and the `legacy_checkout()` branch.
- Removes `tests/test_legacy_checkout.py` (tests only the removed branch).
- No behavior change for users: every request already takes the new path.

## Evidence
- Flag value: `True` in `settings/base.py`; no overrides. `git grep -n NEW_CHECKOUT_ENABLED`
  on main returns only the three lines removed here (output pasted in CHK-301).
- Tenant settings (`settings/tenants/*.py`) checked: none set this flag.
- Dashboard "checkout-path" (linked in CHK-301): 0 requests on the legacy path in the
  last 60 days.
- Rollback: revert the commit; the legacy code returns intact.

## Risk
If I missed a reference (e.g. a script outside this repo reading the setting), it would
fail with `AttributeError`. I think that's unlikely (<10%) given the grep and dashboard.
