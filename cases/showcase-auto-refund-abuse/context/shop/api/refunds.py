# Repository file outside the diff (unchanged by this MR).
from django.http import JsonResponse, HttpResponseForbidden

from billing.refunds import request_refund
from shop.models import Order


def create_refund(request, order_id):
    """POST /orders/<id>/refunds. Customer-facing. Customers may request partial refunds."""
    order = Order.objects.get(pk=order_id)
    if order.customer != request.user.customer:
        return HttpResponseForbidden()
    refund = request_refund(order, int(request.POST["amount_cents"]),
                            request.POST.get("reason", ""), request.user)
    return JsonResponse({"refund": refund.id, "status": refund.status})
