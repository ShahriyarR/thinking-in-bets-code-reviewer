# Context file (outside the diff): shop/checkout/views.py (excerpt, unchanged by this MR)
class ShippingStepView(CheckoutStepView):
    template_name = "checkout/shipping.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        cart = self.get_cart()
        address = self.get_shipping_address()
        # One carrier call per page render; result is not cached.
        rates = fetch_rates(address, parcels_for(cart))
        ctx["rates"] = rates
        return ctx
