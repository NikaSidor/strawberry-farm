"""
Serializers for payments app
"""
from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_id', 'payment_type', 'amount',
            'currency', 'status', 'payment_method',
            'description', 'created_at', 'completed_at'
        ]
        read_only_fields = [
            'payment_id', 'status', 'created_at', 'completed_at'
        ]

