"""
Serializers for subscriptions app
"""
from rest_framework import serializers
from .models import SubscriptionPlan, Subscription, SubscriptionDelivery
from apps.products.serializers import ProductListSerializer


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    savings_per_delivery = serializers.SerializerMethodField()
    
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id', 'name', 'description', 'frequency',
            'product', 'quantity', 'price', 'discount_percentage',
            'savings_per_delivery', 'free_delivery', 'priority_support',
            'is_active'
        ]
    
    def get_savings_per_delivery(self, obj):
        regular_price = float(obj.product.price * obj.quantity)
        subscription_price = float(obj.price)
        return round(regular_price - subscription_price, 2)


class SubscriptionDeliverySerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionDelivery
        fields = [
            'id', 'scheduled_date', 'actual_delivery_date',
            'status', 'amount_charged', 'payment_status', 'notes'
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = SubscriptionPlanSerializer(read_only=True)
    plan_id = serializers.IntegerField(write_only=True)
    deliveries = SubscriptionDeliverySerializer(many=True, read_only=True)
    deliveries_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Subscription
        fields = [
            'id', 'plan', 'plan_id', 'delivery_address', 'status',
            'start_date', 'next_delivery_date', 'end_date',
            'delivery_time_preference', 'special_instructions',
            'deliveries', 'deliveries_count', 'created_at'
        ]
        read_only_fields = ['status', 'start_date', 'next_delivery_date', 'created_at']
    
    def get_deliveries_count(self, obj):
        return obj.deliveries.count()

