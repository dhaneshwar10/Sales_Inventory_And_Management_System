from django.contrib import admin

# Register your models here.
from .models import Product, Inventory, Dealer, Order, OrderItem

admin.site.register(Product)
admin.site.register(Inventory)
admin.site.register(Dealer)
admin.site.register(Order)
admin.site.register(OrderItem)