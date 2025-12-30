"""
Serializers for orders app
"""
from rest_framework import serializers
from .models import Order, OrderItem, Cart, CartItem
from apps.products.serializers import ProductListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    product_info = ProductListSerializer(source='product', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'product_info', 'quantity',
            'unit_price', 'total_price', 'product_name', 'product_unit'
        ]
        read_only_fields = ['total_price', 'product_name', 'product_unit']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'user_name', 'order_type',
            'status', 'delivery_address', 'delivery_date',
            'delivery_time_slot', 'subtotal', 'discount_amount',
            'delivery_cost', 'total', 'payment_method',
            'payment_status', 'paid_at', 'customer_notes',
            'items', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'order_number', 'subtotal', 'total',
            'payment_status', 'paid_at', 'created_at', 'updated_at'
        ]


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    total_price = serializers.SerializerMethodField()
    
    class Meta:
        model = CartItem
        fields = [
            'id', 'product', 'product_id', 'quantity',
            'total_price', 'added_at'
        ]
        read_only_fields = ['added_at']
    
    def get_total_price(self, obj):
        return obj.get_total_price()


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Cart
        fields = ['id', 'items', 'total', 'items_count', 'updated_at']
        read_only_fields = ['updated_at']
    
    def get_total(self, obj):
        return obj.get_total()
    
    def get_items_count(self, obj):
        return obj.items.count()

