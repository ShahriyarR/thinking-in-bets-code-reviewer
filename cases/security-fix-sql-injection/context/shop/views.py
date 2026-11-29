# Repository file outside the diff (unchanged by this MR).
from django.http import JsonResponse

from shop.search import search_products


def search(request):
    q = request.GET.get("q", "")
    sort = request.GET.get("sort", "name")
    rows = search_products(q, sort=sort)
    return JsonResponse({"results": rows})
