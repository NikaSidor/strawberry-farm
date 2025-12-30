"""
Admin configuration for SEO app
"""
from django.contrib import admin
from .models import SEOSettings, Redirect


@admin.register(SEOSettings)
class SEOSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Основная информация', {
            'fields': ('site_name', 'site_description', 'keywords')
        }),
        ('Локальный бизнес', {
            'fields': (
                'business_type', 'address', 'city', 'region',
                'postal_code', 'country', 'phone', 'email'
            )
        }),
        ('Геолокация', {
            'fields': ('latitude', 'longitude')
        }),
        ('Социальные сети', {
            'fields': ('facebook_url', 'instagram_url', 'vk_url', 'youtube_url')
        }),
        ('Аналитика', {
            'fields': ('google_analytics_id', 'yandex_metrika_id')
        }),
    )
    
    def has_add_permission(self, request):
        # Only one instance allowed
        return not SEOSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Cannot delete the only instance
        return False


@admin.register(Redirect)
class RedirectAdmin(admin.ModelAdmin):
    list_display = ['old_path', 'new_path', 'is_permanent', 'is_active', 'created_at']
    list_filter = ['is_permanent', 'is_active', 'created_at']
    search_fields = ['old_path', 'new_path']

