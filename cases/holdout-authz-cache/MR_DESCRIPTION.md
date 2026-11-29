# Cache document permission checks

Profiling shows `can_access` is ~30% of request time on the documents API (it joins
three tables). This caches the result for 5 minutes.

Permissions rarely change, so a short cache is fine. All existing permission tests pass.
