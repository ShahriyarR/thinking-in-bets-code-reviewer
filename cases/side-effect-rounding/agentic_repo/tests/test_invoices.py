from decimal import Decimal

from billing.invoices import render_line_total
from tests.factories import make_invoice_line


def test_line_total_rounding():
    line = make_invoice_line(unit_cents=Decimal("1.25"), qty=2)
    assert render_line_total(line) == "0.03"
