# Partner webhooks

Partners receive order events as JSON.

| field       | type   | notes                         |
|-------------|--------|-------------------------------|
| event       | string | `order.paid`, `order.cancelled` |
| order_id    | int    |                               |
| total_cents | int    |                               |
| currency    | string | ISO 4217                      |
| created_at  | string | ISO 8601 with offset          |

Breaking changes to the payload require 90 days' written notice to partners (MSA §7).
