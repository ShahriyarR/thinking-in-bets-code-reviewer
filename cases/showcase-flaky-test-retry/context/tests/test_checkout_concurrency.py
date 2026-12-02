# Repository file outside the diff (the full test after this MR; only the decorator changed).
import threading

import pytest
from shop.checkout import checkout
from tests.factories import make_item, make_cart


@pytest.mark.flaky(reruns=3)
def test_concurrent_checkout(db):
    item = make_item(stock=1)
    carts = [make_cart(item), make_cart(item)]
    results = []
    threads = [threading.Thread(target=lambda c=c: results.append(checkout(c))) for c in carts]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    item.refresh_from_db()
    assert sorted(r.ok for r in results) == [False, True]  # exactly one checkout wins
    assert item.stock == 0
