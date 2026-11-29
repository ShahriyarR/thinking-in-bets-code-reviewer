# Repository file outside the diff (unchanged by this MR).
# Runs on the 1st of every month via cron. Not covered by the test suite.
from shop.legacy_discounts import monthly_credit
from shop.models import Customer
from billing.invoices import create_invoice


def run():
    for customer in Customer.objects.filter(plan="enterprise"):
        credit = monthly_credit(customer)
        create_invoice(customer, credit_cents=credit)
