"""
URLs for SEO app (sitemap)
"""
from django.urls import path
from .views import sitemap_view, robots_txt_view

urlpatterns = [
    path('', sitemap_view, name='sitemap'),
    path('robots.txt', robots_txt_view, name='robots'),
]

