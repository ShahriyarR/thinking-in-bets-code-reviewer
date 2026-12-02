class Cart:
    def __init__(self, customer):
        self.customer = customer
        self.lines = []

    def add(self, product, qty: int = 1):
        self.lines.append((product, qty))

    @property
    def total_cents(self) -> int:
        return sum(p.base_price_cents * q for p, q in self.lines)
