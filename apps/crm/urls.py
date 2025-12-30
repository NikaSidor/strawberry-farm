"""
URLs for CRM app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import B2BClientViewSet, AutomatedOfferViewSet, OfferSentViewSet

router = DefaultRouter()
router.register(r'clients', B2BClientViewSet, basename='b2b-client')
router.register(r'offers', AutomatedOfferViewSet, basename='automated-offer')
router.register(r'offers-sent', OfferSentViewSet, basename='offer-sent')

urlpatterns = [
    path('', include(router.urls)),
]

