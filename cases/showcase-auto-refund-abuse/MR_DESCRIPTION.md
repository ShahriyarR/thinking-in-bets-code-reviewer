# Auto-approve small refunds

Support spends about 40% of its time on refunds under $50 (SUPPORT-OPS-12). This MR
auto-approves refund requests under $50. Larger refunds still go to an agent.

- Behind the `auto_refunds` flag. Plan: 100% on Monday.
- Unit tests cover under the threshold, at the threshold, and the flag being off.
- Reviewed the limit with Finance: they're fine with $50.
