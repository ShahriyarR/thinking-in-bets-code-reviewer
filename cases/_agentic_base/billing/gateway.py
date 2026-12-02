class GatewayError(Exception):
    pass


class Gateway:
    def charge(self, amount_cents: int, card) -> str:
        raise NotImplementedError

    def refund(self, payment_ref: str, amount_cents: int) -> None:
        raise NotImplementedError


gateway = Gateway()
