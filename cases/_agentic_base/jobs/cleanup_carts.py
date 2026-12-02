# Runs hourly. Deletes carts idle for more than 24 hours.
from datetime import timedelta

from django.utils import timezone


def run(Cart):
    Cart.objects.filter(updated_at__lt=timezone.now() - timedelta(hours=24)).delete()
