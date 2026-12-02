from django.http import JsonResponse

from shop import catalog


def search(request):
    rows = catalog.search(request.GET.get("q", ""))
    return JsonResponse({"items": [{"sku": p.sku, "name": p.name} for p in rows]})
