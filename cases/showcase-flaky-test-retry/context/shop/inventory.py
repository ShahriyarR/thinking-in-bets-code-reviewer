# Repository file outside the diff (unchanged by this MR).
from shop.models import Item


class OutOfStock(Exception):
    pass


def reserve(item_id: int, qty: int) -> None:
    item = Item.objects.get(pk=item_id)
    if item.stock < qty:
        raise OutOfStock(item_id)
    item.stock = item.stock - qty
    item.save(update_fields=["stock"])
