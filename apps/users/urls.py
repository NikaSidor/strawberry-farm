"""
URLs for users app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, DeliveryAddressViewSet

router = DefaultRouter()
router.register(r'', UserViewSet, basename='user')
router.register(r'addresses', DeliveryAddressViewSet, basename='address')

urlpatterns = [
    path('', include(router.urls)),
]

