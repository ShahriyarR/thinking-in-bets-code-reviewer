# Context file (outside the diff): shop/api/me.py (excerpt, unchanged by this MR)
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from shop.orders.history import order_history


@login_required
def my_orders(request):
    try:
        page = max(1, int(request.GET.get("page", 1)))
    except ValueError:
        page = 1
    return JsonResponse({"orders": order_history(request.user.customer, page=page)})
