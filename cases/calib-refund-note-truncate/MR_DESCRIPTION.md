# Truncate refund note sent to Stripe metadata

Support pasted long customer emails into the refund note a few times this week, and
Stripe rejected those refunds with `InvalidRequestError` ("metadata values can be up to
500 characters"). The refund then stayed in `pending` and support had to retry by hand
(SUP-1840, SUP-1846, SUP-1851).

We now cut the note we send to Stripe to 500 characters. The full note is still saved
on our `Refund` row, which is where support reads it from anyway.

Only the metadata changes; the refund amount and everything else sent to Stripe is
untouched. Added a test.
