"""
Admin configuration for orders app
"""
from django.contrib import admin
from .models import Order, OrderItem, Cart, CartItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['total_price', 'product_name', 'product_unit']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_number', 'user', 'order_type', 'status',
        'total', 'payment_status', 'synced_with_1c', 'created_at'
    ]
    list_filter = [
        'status', 'order_type', 'payment_status',
        'synced_with_1c', 'created_at'
    ]
    search_fields = [
        'order_number', 'user__username', 'user__email',
        'one_c_id'
    ]
    readonly_fields = [
        'order_number', 'subtotal', 'total',
        'created_at', 'updated_at', 'last_sync_at'
    ]
    inlines = [OrderItemInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('order_number', 'user', 'order_type', 'status')
        }),
        ('Доставка', {
            'fields': (
                'delivery_address', 'delivery_date',
                'delivery_time_slot'
            )
        }),
        ('Финансы', {
            'fields': (
                'subtotal', 'discount_amount',
                'delivery_cost', 'total'
            )
        }),
        ('Оплата', {
            'fields': (
                'payment_method', 'payment_status', 'paid_at'
            )
        }),
        ('Примечания', {
            'fields': ('customer_notes', 'admin_notes')
        }),
        ('Интеграция с 1С', {
            'fields': (
                'one_c_id', 'synced_with_1c', 'last_sync_at'
            ),
            'classes': ('collapse',)
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'updated_at']
    search_fields = ['user__username', 'user__email']
    inlines = [CartItemInline]

