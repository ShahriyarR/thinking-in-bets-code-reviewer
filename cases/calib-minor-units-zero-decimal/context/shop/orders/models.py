# Context file (outside the diff): shop/orders/models.py (excerpt, unchanged by this MR)
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Order(models.Model):
    customer = models.ForeignKey("customers.Customer", on_delete=models.PROTECT, related_name="orders")
    currency = models.CharField(max_length=3, choices=[(c, c) for c in settings.SUPPORTED_CURRENCIES])
    # Stored with 2 decimal places for every currency; JPY/KRW totals are whole numbers
    # because catalog prices in those currencies are whole numbers (see PriceList.clean()).
    total = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)


class PriceList(models.Model):
    currency = models.CharField(max_length=3, choices=[(c, c) for c in settings.SUPPORTED_CURRENCIES])

    def clean(self):
        if self.currency in ("JPY", "KRW"):
            for entry in self.entries.all():
                if entry.price != entry.price.to_integral_value():
                    raise ValidationError(f"{self.currency} prices must be whole numbers")
