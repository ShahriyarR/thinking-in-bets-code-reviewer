# Context file (outside the diff): shop/customers/views.py (excerpt, unchanged by this MR)
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render


@login_required
def order_history(request):
    customer = request.user.customer
    orders = customer.orders.order_by("-created_at")
    page = Paginator(orders, 20).get_page(request.GET.get("page"))
    return render(request, "customers/order_history.html", {"page": page})
