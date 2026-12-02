# Repository file outside the diff (unchanged by this MR). Attached by the author.

Load test, product page, 2026-11-28, 30 min, production traffic replay.

| metric                                   | before | after |
|------------------------------------------|--------|-------|
| p50 latency                              | 140 ms | 88 ms |
| p99 latency                              | 410 ms | 95 ms |
| inventory lookups completed              | 100 %  | 38 %  |
| "Check availability at checkout" shown   | 0 %    | 62 %  |
| add-to-cart rate                         | 7.9 %  | 6.1 % |
| error rate                               | 0.2 %  | 0.2 % |
