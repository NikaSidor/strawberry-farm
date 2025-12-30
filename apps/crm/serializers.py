"""
Serializers for CRM app
"""
from rest_framework import serializers
from .models import B2BClient, AutomatedOffer, OfferSent, ClientNote


class B2BClientSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='user.company_name', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    
    class Meta:
        model = B2BClient
        fields = [
            'id', 'company_name', 'email', 'phone',
            'client_type', 'status', 'contact_person', 'position',
            'preferred_delivery_day', 'minimum_order_quantity',
            'custom_discount_percentage', 'total_orders',
            'total_spent', 'average_order_value', 'last_order_date',
            'notes', 'created_at'
        ]
        read_only_fields = [
            'total_orders', 'total_spent', 'average_order_value',
            'last_order_date', 'created_at'
        ]


class ClientNoteSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    
    class Meta:
        model = ClientNote
        fields = [
            'id', 'note', 'is_important', 'author',
            'author_name', 'created_at'
        ]
        read_only_fields = ['author', 'created_at']


class AutomatedOfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = AutomatedOffer
        fields = [
            'id', 'name', 'description', 'trigger_type',
            'inactive_days', 'minimum_order_value',
            'discount_percentage', 'email_template',
            'is_active'
        ]


class OfferSentSerializer(serializers.ModelSerializer):
    client = B2BClientSerializer(read_only=True)
    offer = AutomatedOfferSerializer(read_only=True)
    
    class Meta:
        model = OfferSent
        fields = [
            'id', 'client', 'offer', 'sent_at',
            'opened_at', 'converted', 'conversion_date'
        ]

