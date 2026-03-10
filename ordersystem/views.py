from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from .models import Product, Inventory, Dealer, Order
from .serializers import (
    ProductSerializer,
    InventorySerializer,
    DealerSerializer,
    OrderSerializer
)


# -------------------------
# Product API
# -------------------------
class ProductViewSet(viewsets.ModelViewSet):

    queryset = Product.objects.all()
    serializer_class = ProductSerializer


# -------------------------
# Dealer API
# -------------------------
class DealerViewSet(viewsets.ModelViewSet):

    queryset = Dealer.objects.all()
    serializer_class = DealerSerializer


# -------------------------
# Inventory API
# -------------------------
class InventoryViewSet(viewsets.ModelViewSet):

    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer


# -------------------------
# Order API
# -------------------------
class OrderViewSet(viewsets.ModelViewSet):

    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    # Confirm Order
    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):

        order = self.get_object()

        if order.status != "draft":
            return Response(
                {"error": "Only draft orders can be confirmed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        for item in order.items.all():

            inventory = item.product.inventory

            if item.quantity > inventory.quantity:

                return Response(
                    {
                        "error": f"Insufficient stock for {item.product.name}. "
                                 f"Available: {inventory.quantity}, "
                                 f"Requested: {item.quantity}"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Deduct stock
        for item in order.items.all():

            inventory = item.product.inventory
            inventory.quantity -= item.quantity
            inventory.save()

        order.status = "confirmed"
        order.save()

        return Response({"message": "Order confirmed successfully"})


    # Deliver Order
    @action(detail=True, methods=["post"])
    def deliver(self, request, pk=None):

        order = self.get_object()

        if order.status != "confirmed":
            return Response(
                {"error": "Only confirmed orders can be delivered"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = "delivered"
        order.save()

        return Response({"message": "Order delivered successfully"})