class PricingService:
    def __init__(self, region):
        self.region = region

    def total(self, order) -> int:
        subtotal = sum(i.price_cents * i.qty for i in order.items)
        return subtotal + subtotal * self.region.tax_rate_bp // 10000
