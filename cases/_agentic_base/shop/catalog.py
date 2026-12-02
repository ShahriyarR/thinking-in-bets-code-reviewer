from shop.models import Product


def get(sku: str) -> Product:
    return Product.objects.get(sku=sku)


def search(term: str, limit: int = 20):
    return Product.objects.filter(name__icontains=term).order_by("name")[:limit]
