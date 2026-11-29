# Repository file outside the diff (unchanged by this MR).

`shop/settings/tenants/` contains: acme_enterprise.py, globex.py, initech.py.
None of them mention NEW_CHECKOUT_ENABLED (they set TENANT, LOCALE, and
LEGACY_DISCOUNTS_ENABLED only).
