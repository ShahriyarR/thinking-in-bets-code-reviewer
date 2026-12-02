# Context file (outside the diff): shop/payments/models.py (excerpt, unchanged by this MR)
from django.db import models


class RefundStatus(models.TextChoices):
    PENDING = "pending"
    SUBMITTED = "submitted"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class Refund(models.Model):
    payment = models.ForeignKey("payments.Payment", on_delete=models.PROTECT, related_name="refunds")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=RefundStatus.choices)
    stripe_refund_id = models.CharField(max_length=64, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
