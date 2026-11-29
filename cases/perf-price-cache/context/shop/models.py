# Repository file outside the diff (unchanged by this MR).
from django.db import models
from django.utils import timezone


class Product(models.Model):
    name = models.CharField(max_length=200)
    base_price_cents = models.IntegerField()  # edited by merchandisers in the admin

    def current_price_cents(self) -> int:
        now = timezone.now()
        sale = self.flash_sales.filter(starts_at__lte=now, ends_at__gt=now).first()
        if sale:
            return self.base_price_cents * (100 - sale.percent_off) // 100
        return self.base_price_cents


class FlashSale(models.Model):
    product = models.ForeignKey(Product, related_name="flash_sales", on_delete=models.CASCADE)
    percent_off = models.IntegerField()
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
