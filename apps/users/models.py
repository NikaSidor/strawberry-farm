"""
Модели пользователей и профилей
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Расширенная модель пользователя"""
    USER_TYPE_CHOICES = [
        ('retail', 'Розничный покупатель'),
        ('b2b', 'B2B клиент'),
    ]
    
    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        default='retail',
        verbose_name='Тип пользователя'
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Аватар')
    
    # B2B specific fields
    company_name = models.CharField(max_length=255, blank=True, verbose_name='Название компании')
    inn = models.CharField(max_length=12, blank=True, verbose_name='ИНН')
    kpp = models.CharField(max_length=9, blank=True, verbose_name='КПП')
    legal_address = models.TextField(blank=True, verbose_name='Юридический адрес')
    
    # Preferences
    email_notifications = models.BooleanField(default=True, verbose_name='Email уведомления')
    sms_notifications = models.BooleanField(default=False, verbose_name='SMS уведомления')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.get_full_name() or self.username


class DeliveryAddress(models.Model):
    """Адреса доставки пользователей"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='delivery_addresses',
        verbose_name='Пользователь'
    )
    title = models.CharField(max_length=100, verbose_name='Название адреса')
    full_address = models.TextField(verbose_name='Полный адрес')
    city = models.CharField(max_length=100, verbose_name='Город')
    postal_code = models.CharField(max_length=10, verbose_name='Почтовый индекс')
    
    # Координаты для расчета доставки
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name='Широта'
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name='Долгота'
    )
    
    is_default = models.BooleanField(default=False, verbose_name='Адрес по умолчанию')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    class Meta:
        verbose_name = 'Адрес доставки'
        verbose_name_plural = 'Адреса доставки'
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"
    
    def save(self, *args, **kwargs):
        # Если это адрес по умолчанию, убрать флаг у других
        if self.is_default:
            DeliveryAddress.objects.filter(
                user=self.user,
                is_default=True
            ).exclude(id=self.id).update(is_default=False)
        super().save(*args, **kwargs)

