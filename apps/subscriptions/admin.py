"""
Admin configuration for subscriptions app
"""
from django.contrib import admin
from .models import SubscriptionPlan, Subscription, SubscriptionDelivery


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'product', 'frequency', 'quantity',
        'price', 'discount_percentage', 'is_active'
    ]
    list_filter = ['frequency', 'is_active', 'free_delivery']
    search_fields = ['name', 'description', 'product__name']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'plan', 'status', 'start_date',
        'next_delivery_date', 'created_at'
    ]
    list_filter = ['status', 'plan__frequency', 'start_date']
    search_fields = ['user__username', 'user__email', 'plan__name']
    readonly_fields = ['stripe_subscription_id', 'created_at', 'updated_at']
    
    actions = ['pause_subscriptions', 'resume_subscriptions', 'cancel_subscriptions']
    
    def pause_subscriptions(self, request, queryset):
        for subscription in queryset:
            subscription.pause()
        self.message_user(request, f"Приостановлено подписок: {queryset.count()}")
    pause_subscriptions.short_description = "Приостановить выбранные подписки"
    
    def resume_subscriptions(self, request, queryset):
        for subscription in queryset:
            subscription.resume()
        self.message_user(request, f"Возобновлено подписок: {queryset.count()}")
    resume_subscriptions.short_description = "Возобновить выбранные подписки"
    
    def cancel_subscriptions(self, request, queryset):
        for subscription in queryset:
            subscription.cancel()
        self.message_user(request, f"Отменено подписок: {queryset.count()}")
    cancel_subscriptions.short_description = "Отменить выбранные подписки"


@admin.register(SubscriptionDelivery)
class SubscriptionDeliveryAdmin(admin.ModelAdmin):
    list_display = [
        'subscription', 'scheduled_date', 'actual_delivery_date',
        'status', 'payment_status', 'amount_charged'
    ]
    list_filter = ['status', 'payment_status', 'scheduled_date']
    search_fields = ['subscription__user__username', 'subscription__plan__name']
    readonly_fields = ['created_at', 'updated_at']

