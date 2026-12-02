from django.db import models


class Customer(models.Model):
    email = models.EmailField(unique=True)
    default_currency = models.CharField(max_length=3, default="EUR")


class Product(models.Model):
    sku = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=200)
    base_price_cents = models.IntegerField()


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    total_cents = models.IntegerField()
    currency = models.CharField(max_length=3)
    status = models.CharField(max_length=20, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    payment_ref = models.CharField(max_length=64, blank=True)
