# Repository file outside the diff (unchanged by this MR).
from billing.refunds import refund_amount
from billing.gateway import gateway


def cancel_subscription(subscription, cancelled_at):
    """Called by the cancel endpoint and by the nightly dunning job.

    The dunning job cancels subscriptions whose renewal payment failed; it runs
    up to 7 days after period_end.
    """
    amount = refund_amount(subscription, cancelled_at)
    if amount:
        gateway.refund(subscription.customer.payment_ref, amount)
    subscription.delete()
