from shop.cart import Cart


def test_total(product_factory):
    cart = Cart(customer=None)
    cart.add(product_factory(price=250), 2)
    assert cart.total_cents == 500
