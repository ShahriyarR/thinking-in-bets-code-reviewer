from django.http import JsonResponse

from shop.models import Order


def detail(request, order_id):
    order = Order.objects.get(pk=order_id, customer=request.user.customer)
    return JsonResponse({"id": order.id, "status": order.status, "total_cents": order.total_cents})
