"""
Модели для SEO
"""
from django.db import models


class SEOSettings(models.Model):
    """Глобальные SEO настройки"""
    site_name = models.CharField(max_length=200, verbose_name='Название сайта')
    site_description = models.TextField(verbose_name='Описание сайта')
    keywords = models.TextField(verbose_name='Ключевые слова')
    
    # Local Business SEO
    business_type = models.CharField(
        max_length=100,
        default='FarmProductsStore',
        verbose_name='Тип бизнеса (Schema.org)'
    )
    address = models.TextField(verbose_name='Адрес')
    city = models.CharField(max_length=100, verbose_name='Город')
    region = models.CharField(max_length=100, verbose_name='Регион')
    postal_code = models.CharField(max_length=20, verbose_name='Индекс')
    country = models.CharField(max_length=2, default='RU', verbose_name='Страна')
    
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    email = models.EmailField(verbose_name='Email')
    
    # Coordinates for Google Maps
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        verbose_name='Широта'
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        verbose_name='Долгота'
    )
    
    # Social media
    facebook_url = models.URLField(blank=True, verbose_name='Facebook')
    instagram_url = models.URLField(blank=True, verbose_name='Instagram')
    vk_url = models.URLField(blank=True, verbose_name='VK')
    youtube_url = models.URLField(blank=True, verbose_name='YouTube')
    
    # Analytics
    google_analytics_id = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Google Analytics ID'
    )
    yandex_metrika_id = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Яндекс.Метрика ID'
    )
    
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'SEO настройки'
        verbose_name_plural = 'SEO настройки'
    
    def __str__(self):
        return self.site_name
    
    def save(self, *args, **kwargs):
        # Singleton pattern - only one instance
        self.pk = 1
        super().save(*args, **kwargs)
    
    @classmethod
    def get_settings(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj


class Redirect(models.Model):
    """301/302 редиректы"""
    old_path = models.CharField(
        max_length=500,
        unique=True,
        verbose_name='Старый путь'
    )
    new_path = models.CharField(
        max_length=500,
        verbose_name='Новый путь'
    )
    is_permanent = models.BooleanField(
        default=True,
        verbose_name='Постоянный редирект (301)'
    )
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    class Meta:
        verbose_name = 'Редирект'
        verbose_name_plural = 'Редиректы'
        ordering = ['old_path']
    
    def __str__(self):
        return f"{self.old_path} → {self.new_path}"

