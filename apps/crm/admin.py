"""
Admin configuration for CRM app
"""
from django.contrib import admin
from .models import B2BClient, AutomatedOffer, OfferSent, ClientNote


class ClientNoteInline(admin.TabularInline):
    model = ClientNote
    extra = 1
    readonly_fields = ['created_at']


@admin.register(B2BClient)
class B2BClientAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'client_type', 'status', 'contact_person',
        'total_orders', 'total_spent', 'average_order_value',
        'last_order_date', 'account_manager'
    ]
    list_filter = ['status', 'client_type', 'created_at']
    search_fields = [
        'user__company_name', 'contact_person',
        'user__email', 'user__phone'
    ]
    readonly_fields = [
        'total_orders', 'total_spent', 'average_order_value',
        'last_order_date', 'created_at', 'updated_at'
    ]
    inlines = [ClientNoteInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'client_type', 'status')
        }),
        ('Контакты', {
            'fields': ('contact_person', 'position')
        }),
        ('Предпочтения', {
            'fields': (
                'preferred_delivery_day', 'minimum_order_quantity',
                'custom_discount_percentage'
            )
        }),
        ('Статистика', {
            'fields': (
                'total_orders', 'total_spent',
                'average_order_value', 'last_order_date'
            )
        }),
        ('Менеджмент', {
            'fields': ('account_manager', 'notes')
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['update_client_statistics']
    
    def update_client_statistics(self, request, queryset):
        for client in queryset:
            client.update_statistics()
        self.message_user(request, f"Статистика обновлена для {queryset.count()} клиентов")
    update_client_statistics.short_description = "Обновить статистику"


@admin.register(AutomatedOffer)
class AutomatedOfferAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'trigger_type', 'discount_percentage',
        'is_active', 'created_at'
    ]
    list_filter = ['trigger_type', 'is_active', 'created_at']
    search_fields = ['name', 'description']


@admin.register(OfferSent)
class OfferSentAdmin(admin.ModelAdmin):
    list_display = [
        'client', 'offer', 'sent_at', 'opened_at',
        'converted', 'conversion_date'
    ]
    list_filter = ['converted', 'sent_at']
    search_fields = ['client__user__company_name', 'offer__name']
    readonly_fields = ['sent_at']


@admin.register(ClientNote)
class ClientNoteAdmin(admin.ModelAdmin):
    list_display = ['client', 'author', 'is_important', 'created_at']
    list_filter = ['is_important', 'created_at']
    search_fields = ['client__user__company_name', 'note']
    readonly_fields = ['created_at']

