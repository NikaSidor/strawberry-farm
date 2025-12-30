"""
Serializers for users app
"""
from rest_framework import serializers
from .models import User, DeliveryAddress


class UserSerializer(serializers.ModelSerializer):
    """Serializer для модели User"""
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'full_name', 'user_type', 'phone', 'avatar',
            'company_name', 'inn', 'kpp', 'legal_address',
            'email_notifications', 'sms_notifications',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_full_name(self, obj):
        return obj.get_full_name()


class DeliveryAddressSerializer(serializers.ModelSerializer):
    """Serializer для модели DeliveryAddress"""
    
    class Meta:
        model = DeliveryAddress
        fields = [
            'id', 'title', 'full_address', 'city', 'postal_code',
            'latitude', 'longitude', 'is_default', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

