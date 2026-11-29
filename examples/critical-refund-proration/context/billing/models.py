# Repository file outside the diff (unchanged by this MR).
from django.db import models


class Subscription(models.Model):
    PLAN_CHOICES = [("monthly", "Monthly"), ("annual", "Annual"), ("trial", "Trial")]

    customer = models.ForeignKey("shop.Customer", on_delete=models.PROTECT)
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES)
    amount_paid_cents = models.IntegerField()  # 0 for trials
    started_at = models.DateTimeField()        # USE_TZ = True: always timezone-aware
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()        # == period_start for trials
