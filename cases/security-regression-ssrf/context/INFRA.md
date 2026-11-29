# Repository file outside the diff (unchanged by this MR).

App servers run on cloud VMs with the instance metadata service at
169.254.169.254 (IMDSv1 enabled). Internal services reachable from app servers:
`http://admin.internal:8080`, `http://payments-internal:9000`, Redis on 6379.
Session cookies are scoped to the main app origin.
