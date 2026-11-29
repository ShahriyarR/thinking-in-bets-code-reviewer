# Repository file outside the diff (unchanged by this MR).
from shop.settings.base import *  # noqa: F401,F403

TENANT = "acme"
# Contracted until 2027-06-30, see SALES-112. Do not remove without Sales sign-off.
LEGACY_DISCOUNTS_ENABLED = True
