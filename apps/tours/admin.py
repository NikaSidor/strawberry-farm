"""
Admin configuration for tours app
"""
from django.contrib import admin
from .models import Tour, TourSlot, TourBooking, TourAvailability


class TourSlotInline(admin.TabularInline):
    model = TourSlot
    extra = 1


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'duration', 'price_per_person',
        'max_participants', 'is_active', 'is_seasonal'
    ]
    list_filter = ['is_active', 'is_seasonal', 'created_at']
    search_fields = ['title', 'description']
    inlines = [TourSlotInline]


@admin.register(TourBooking)
class TourBookingAdmin(admin.ModelAdmin):
    list_display = [
        'tour', 'user', 'booking_date', 'booking_time',
        'adults_count', 'children_count', 'status',
        'payment_status', 'created_at'
    ]
    list_filter = ['status', 'payment_status', 'booking_date']
    search_fields = [
        'user__username', 'user__email', 'contact_phone',
        'contact_email', 'tour__title'
    ]
    readonly_fields = ['total_price', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('tour', 'user', 'booking_date', 'booking_time')
        }),
        ('Участники', {
            'fields': ('adults_count', 'children_count', 'total_price')
        }),
        ('Контакты', {
            'fields': ('contact_phone', 'contact_email')
        }),
        ('Статус', {
            'fields': ('status', 'payment_status', 'paid_at')
        }),
        ('Примечания', {
            'fields': ('customer_notes', 'admin_notes', 'reminder_sent')
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TourAvailability)
class TourAvailabilityAdmin(admin.ModelAdmin):
    list_display = ['tour', 'date', 'is_available', 'reason']
    list_filter = ['is_available', 'date', 'tour']
    search_fields = ['tour__title', 'reason']

