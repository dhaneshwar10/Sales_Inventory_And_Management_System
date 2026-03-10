
from rest_framework import serializers
from .models import Product, Inventory, Dealer, Order, OrderItem


# -----------------------
# Product Serializer
# -----------------------
class ProductSerializer(serializers.ModelSerializer):

    stock = serializers.IntegerField(source="inventory.quantity", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "price",
            "description",
            "stock",
            "created_at"
        ]


# -----------------------
# Inventory Serializer
# -----------------------
class InventorySerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = Inventory
        fields = ["id", "product", "product_name", "quantity", "updated_at"]


# -----------------------
# Dealer Serializer
# -----------------------
class DealerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Dealer
        fields = "__all__"


# -----------------------
# Order Item Serializer
# -----------------------
class OrderItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "product_name",
            "quantity",
            "unit_price",
            "line_total"
        ]
        read_only_fields = ["line_total"]


# -----------------------
# Order Serializer
# -----------------------
class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True)

    dealer_name = serializers.CharField(source="dealer.name", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "dealer",
            "dealer_name",
            "status",
            "total_amount",
            "items",
            "created_at"
        ]

    def create(self, validated_data):

        items_data = validated_data.pop("items")

        order = Order.objects.create(**validated_data)

        total = 0

        for item in items_data:

            product = item["product"]
            quantity = item["quantity"]

            unit_price = product.price
            line_total = quantity * unit_price

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=unit_price,
                line_total=line_total
            )

            total += line_total

        order.total_amount = total
        order.save()

        return order