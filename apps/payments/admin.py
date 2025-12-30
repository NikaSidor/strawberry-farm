"""
Admin configuration for payments app
"""
from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'payment_id', 'user', 'payment_type', 'amount',
        'currency', 'status', 'payment_method', 'created_at'
    ]
    list_filter = ['status', 'payment_type', 'created_at']
    search_fields = [
        'payment_id', 'stripe_payment_intent_id',
        'user__username', 'user__email'
    ]
    readonly_fields = [
        'payment_id', 'stripe_payment_intent_id',
        'created_at', 'updated_at', 'completed_at'
    ]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('payment_id', 'stripe_payment_intent_id', 'user')
        }),
        ('Связанные объекты', {
            'fields': ('payment_type', 'order', 'subscription', 'tour_booking')
        }),
        ('Сумма', {
            'fields': ('amount', 'currency')
        }),
        ('Статус', {
            'fields': ('status', 'payment_method', 'description')
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )

