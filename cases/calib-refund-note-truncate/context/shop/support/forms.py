# Context file (outside the diff): shop/support/forms.py (excerpt, unchanged by this MR)
from decimal import Decimal

from django import forms


class RefundForm(forms.Form):
    amount = forms.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0.01"))
    # Optional: CharField(required=False) yields "" (never None) when left blank.
    note = forms.CharField(required=False, widget=forms.Textarea)
