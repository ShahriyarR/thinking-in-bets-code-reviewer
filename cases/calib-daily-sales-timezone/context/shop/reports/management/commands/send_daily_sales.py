# Context file (outside the diff): shop/reports/management/commands/send_daily_sales.py (unchanged by this MR)
# Scheduled by cron at 06:00 Europe/Berlin (deploy/cron.yaml).
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.management.base import BaseCommand

from shop.reports.daily import daily_sales
from shop.reports.mail import send_report


class Command(BaseCommand):
    help = "Email yesterday's sales (store timezone) to finance."

    def handle(self, *args, **options):
        yesterday = datetime.now(ZoneInfo(settings.STORE_TIMEZONE)).date() - timedelta(days=1)
        send_report(daily_sales(yesterday))
