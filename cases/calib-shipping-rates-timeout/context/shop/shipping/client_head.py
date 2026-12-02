# Context file (outside the diff): shop/shipping/client.py lines 1-11 (unchanged by this MR)
import logging
from dataclasses import dataclass
from decimal import Decimal

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

_session = requests.Session()
_session.headers["Authorization"] = f"Bearer {settings.SHIPPING_RATES_API_KEY}"
# (no HTTPAdapter / Retry is mounted on _session anywhere in the repo)
