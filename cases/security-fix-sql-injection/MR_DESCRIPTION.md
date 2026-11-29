# Fix SQL injection in product search (SEC-77)

SEC-77 reported SQL injection through the `q` parameter of `/search`. The query is
now parameterized, and there is a regression test with the reported payload.

Fixes SEC-77.
