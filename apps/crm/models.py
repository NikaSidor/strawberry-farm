"""
Модели CRM для B2B клиентов
"""
from django.db import models
from django.utils import timezone


class B2BClient(models.Model):
    """B2B клиенты (рестораны, кондитерские)"""
    CLIENT_TYPE_CHOICES = [
        ('restaurant', 'Ресторан'),
        ('cafe', 'Кафе'),
        ('confectionery', 'Кондитерская'),
        ('hotel', 'Отель'),
        ('retail', 'Розничная сеть'),
        ('other', 'Другое'),
    ]
    
    STATUS_CHOICES = [
        ('lead', 'Лид'),
        ('active', 'Активный'),
        ('inactive', 'Неактивный'),
        ('vip', 'VIP'),
    ]
    
    user = models.OneToOneField(
        'users.User',
        on_delete=models.CASCADE,
        related_name='b2b_profile',
        verbose_name='Пользователь'
    )
    
    # Company info
    client_type = models.CharField(
        max_length=20,
        choices=CLIENT_TYPE_CHOICES,
        verbose_name='Тип клиента'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='lead',
        verbose_name='Статус'
    )
    
    # Contact person
    contact_person = models.CharField(
        max_length=200,
        verbose_name='Контактное лицо'
    )
    position = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Должность'
    )
    
    # Preferences
    preferred_delivery_day = models.IntegerField(
        choices=[(i, f'{i}') for i in range(7)],
        null=True,
        blank=True,
        verbose_name='Предпочтительный день доставки'
    )
    minimum_order_quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Минимальный объем заказа'
    )
    
    # Discount
    custom_discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name='Персональная скидка (%)'
    )
    
    # Statistics
    total_orders = models.IntegerField(default=0, verbose_name='Всего заказов')
    total_spent = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name='Общая сумма покупок'
    )
    average_order_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Средний чек'
    )
    last_order_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата последнего заказа'
    )
    
    # Manager
    account_manager = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_clients',
        verbose_name='Менеджер'
    )
    
    notes = models.TextField(blank=True, verbose_name='Заметки')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'B2B клиент'
        verbose_name_plural = 'B2B клиенты'
        ordering = ['-total_spent']
    
    def __str__(self):
        return f"{self.user.company_name} ({self.get_client_type_display()})"
    
    def update_statistics(self):
        """Обновить статистику клиента"""
        from apps.orders.models import Order
        
        orders = Order.objects.filter(
            user=self.user,
            status='delivered'
        )
        
        self.total_orders = orders.count()
        self.total_spent = sum(order.total for order in orders)
        
        if self.total_orders > 0:
            self.average_order_value = self.total_spent / self.total_orders
            self.last_order_date = orders.latest('created_at').created_at.date()
        
        self.save()


class AutomatedOffer(models.Model):
    """Автоматические предложения для B2B клиентов"""
    TRIGGER_TYPE_CHOICES = [
        ('inactive', 'Неактивность'),
        ('high_volume', 'Большой объем'),
        ('seasonal', 'Сезонное'),
        ('new_product', 'Новый продукт'),
    ]
    
    name = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    
    trigger_type = models.CharField(
        max_length=20,
        choices=TRIGGER_TYPE_CHOICES,
        verbose_name='Тип триггера'
    )
    
    # Conditions
    inactive_days = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Дней неактивности'
    )
    minimum_order_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Минимальная сумма заказа'
    )
    
    # Offer details
    discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name='Процент скидки'
    )
    email_template = models.TextField(verbose_name='Шаблон письма')
    
    is_active = models.BooleanField(default=True, verbose_name='Активно')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Автоматическое предложение'
        verbose_name_plural = 'Автоматические предложения'
    
    def __str__(self):
        return self.name


class OfferSent(models.Model):
    """История отправленных предложений"""
    client = models.ForeignKey(
        B2BClient,
        on_delete=models.CASCADE,
        related_name='offers_received',
        verbose_name='Клиент'
    )
    offer = models.ForeignKey(
        AutomatedOffer,
        on_delete=models.CASCADE,
        related_name='sent_offers',
        verbose_name='Предложение'
    )
    
    sent_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отправки')
    opened_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата открытия'
    )
    converted = models.BooleanField(default=False, verbose_name='Конвертировано')
    conversion_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата конверсии'
    )
    
    class Meta:
        verbose_name = 'Отправленное предложение'
        verbose_name_plural = 'Отправленные предложения'
        ordering = ['-sent_at']
    
    def __str__(self):
        return f"{self.client} - {self.offer} - {self.sent_at}"


class ClientNote(models.Model):
    """Заметки о клиентах"""
    client = models.ForeignKey(
        B2BClient,
        on_delete=models.CASCADE,
        related_name='client_notes',
        verbose_name='Клиент'
    )
    author = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        verbose_name='Автор'
    )
    
    note = models.TextField(verbose_name='Заметка')
    is_important = models.BooleanField(default=False, verbose_name='Важное')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    class Meta:
        verbose_name = 'Заметка о клиенте'
        verbose_name_plural = 'Заметки о клиентах'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.client} - {self.created_at}"

