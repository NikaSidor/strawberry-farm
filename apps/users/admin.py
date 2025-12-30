"""
Admin configuration for users app
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, DeliveryAddress


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'user_type', 'company_name', 'is_staff', 'created_at']
    list_filter = ['user_type', 'is_staff', 'is_active', 'created_at']
    search_fields = ['username', 'email', 'company_name', 'inn']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('user_type', 'phone', 'avatar')
        }),
        ('B2B информация', {
            'fields': ('company_name', 'inn', 'kpp', 'legal_address')
        }),
        ('Настройки уведомлений', {
            'fields': ('email_notifications', 'sms_notifications')
        }),
    )


@admin.register(DeliveryAddress)
class DeliveryAddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'city', 'is_default', 'created_at']
    list_filter = ['city', 'is_default', 'created_at']
    search_fields = ['user__username', 'user__email', 'full_address', 'city']
    readonly_fields = ['created_at']

