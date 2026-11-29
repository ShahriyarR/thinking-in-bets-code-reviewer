# Deprecate /v1/orders

Nobody uses v1 anymore; everyone migrated to v2 last year. This adds deprecation
headers and a sunset date two weeks out. After that we'll delete the endpoint in a
follow-up MR.

Also logs a warning whenever v1 is called so we can see if anything still hits it.
