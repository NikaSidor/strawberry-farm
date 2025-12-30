"""
URL configuration for Strawberry Farm project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="Strawberry Farm API",
        default_version='v1',
        description="API документация для платформы Премиум ягоды",
        contact=openapi.Contact(email="info@premiumagody.ru"),
        license=openapi.License(name="Proprietary"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API Documentation
    path('api/swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # API endpoints
    path('api/users/', include('apps.users.urls')),
    path('api/products/', include('apps.products.urls')),
    path('api/subscriptions/', include('apps.subscriptions.urls')),
    path('api/orders/', include('apps.orders.urls')),
    path('api/tours/', include('apps.tours.urls')),
    path('api/crm/', include('apps.crm.urls')),
    path('api/blog/', include('apps.blog.urls')),
    path('api/payments/', include('apps.payments.urls')),
    
    # CKEditor
    path('ckeditor/', include('ckeditor_uploader.urls')),
    
    # Sitemap & robots.txt
    path('sitemap.xml', include('apps.seo.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom admin site branding
admin.site.site_header = "Премиум ягоды - Администрирование"
admin.site.site_title = "Премиум ягоды"
admin.site.index_title = "Панель управления"

