# Context file (outside the diff): tests/conftest.py (excerpt, unchanged by this MR)
# Tests run against Postgres (docker-compose.test.yml), not SQLite.
import pytest

from shop.promotions.models import Coupon


@pytest.fixture
def coupon_factory():
    def make(code="TEST10", percent_off=10, **kwargs):
        return Coupon.objects.create(code=code, percent_off=percent_off, **kwargs)

    return make


@pytest.fixture
def order_factory(customer):
    from tests.factories import OrderFactory

    def make(**kwargs):
        return OrderFactory(customer=customer, **kwargs)

    return make
