# Context file (outside the diff): shop/checkout/services.py (excerpt, unchanged by this MR)
from django.db import transaction

from shop.promotions.services import CouponError, redeem_coupon


class CheckoutError(Exception):
    pass


def place_order(cart, coupon_code: str | None = None):
    with transaction.atomic():
        order = create_order_from_cart(cart)
        if coupon_code:
            try:
                coupon = redeem_coupon(coupon_code, order)
            except CouponError as exc:
                # Rolls back the order and anything redeem_coupon wrote.
                raise CheckoutError(f"coupon {coupon_code} cannot be used") from exc
            order.discount = coupon.discount_for(order.subtotal)
            order.total = order.subtotal - order.discount + order.shipping
            order.save(update_fields=["discount", "total"])
        reserve_stock(order)
        return order
