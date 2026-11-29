# Repository file outside the diff (unchanged by this MR).

- Offboarding: when an employee leaves, their Membership rows are deleted and access
  must end immediately (customer contracts require revocation "without undue delay").
- `tests/test_permissions.py` calls `can_access` once per test with fresh users; the
  test settings use the dummy cache backend (`django.core.cache.backends.dummy`).
