"""
Модели подписок на регулярные поставки
"""
from django.db import models
from django.utils import timezone
from dateutil.relativedelta import relativedelta


class SubscriptionPlan(models.Model):
    """Планы подписки"""
    FREQUENCY_CHOICES = [
        ('weekly', 'Еженедельно'),
        ('biweekly', 'Раз в 2 недели'),
        ('monthly', 'Ежемесячно'),
    ]
    
    name = models.CharField(max_length=200, verbose_name='Название плана')
    description = models.TextField(verbose_name='Описание')
    frequency = models.CharField(
        max_length=20,
        choices=FREQUENCY_CHOICES,
        verbose_name='Частота доставки'
    )
    
    # Продукт и количество
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='subscription_plans',
        verbose_name='Продукт'
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Количество за доставку'
    )
    
    # Pricing
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Цена за доставку'
    )
    discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name='Процент скидки'
    )
    
    # Features
    free_delivery = models.BooleanField(default=False, verbose_name='Бесплатная доставка')
    priority_support = models.BooleanField(default=False, verbose_name='Приоритетная поддержка')
    
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'План подписки'
        verbose_name_plural = 'Планы подписки'
        ordering = ['frequency', 'price']
    
    def __str__(self):
        return f"{self.name} - {self.get_frequency_display()}"


class Subscription(models.Model):
    """Активные подписки пользователей"""
    STATUS_CHOICES = [
        ('active', 'Активна'),
        ('paused', 'Приостановлена'),
        ('cancelled', 'Отменена'),
        ('expired', 'Истекла'),
    ]
    
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Пользователь'
    )
    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        related_name='subscriptions',
        verbose_name='План'
    )
    delivery_address = models.ForeignKey(
        'users.DeliveryAddress',
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Адрес доставки'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name='Статус'
    )
    
    # Dates
    start_date = models.DateField(verbose_name='Дата начала')
    next_delivery_date = models.DateField(verbose_name='Дата следующей доставки')
    end_date = models.DateField(null=True, blank=True, verbose_name='Дата окончания')
    
    # Payment
    stripe_subscription_id = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='ID подписки в Stripe'
    )
    
    # Preferences
    delivery_time_preference = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Предпочитаемое время доставки'
    )
    special_instructions = models.TextField(
        blank=True,
        verbose_name='Особые инструкции'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.plan.name}"
    
    def calculate_next_delivery_date(self):
        """Рассчитать дату следующей доставки"""
        if self.plan.frequency == 'weekly':
            return self.next_delivery_date + relativedelta(weeks=1)
        elif self.plan.frequency == 'biweekly':
            return self.next_delivery_date + relativedelta(weeks=2)
        elif self.plan.frequency == 'monthly':
            return self.next_delivery_date + relativedelta(months=1)
        return self.next_delivery_date
    
    def pause(self):
        """Приостановить подписку"""
        self.status = 'paused'
        self.save()
    
    def resume(self):
        """Возобновить подписку"""
        if self.status == 'paused':
            self.status = 'active'
            # Пересчитать дату следующей доставки
            self.next_delivery_date = timezone.now().date() + relativedelta(weeks=1)
            self.save()
    
    def cancel(self):
        """Отменить подписку"""
        self.status = 'cancelled'
        self.end_date = timezone.now().date()
        self.save()


class SubscriptionDelivery(models.Model):
    """История доставок по подписке"""
    STATUS_CHOICES = [
        ('scheduled', 'Запланирована'),
        ('processing', 'В обработке'),
        ('shipped', 'Отправлена'),
        ('delivered', 'Доставлена'),
        ('failed', 'Не удалось доставить'),
        ('skipped', 'Пропущена'),
    ]
    
    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.CASCADE,
        related_name='deliveries',
        verbose_name='Подписка'
    )
    order = models.OneToOneField(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subscription_delivery',
        verbose_name='Заказ'
    )
    
    scheduled_date = models.DateField(verbose_name='Запланированная дата')
    actual_delivery_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Фактическая дата доставки'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled',
        verbose_name='Статус'
    )
    
    # Payment
    amount_charged = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Сумма списания'
    )
    payment_status = models.CharField(
        max_length=50,
        default='pending',
        verbose_name='Статус оплаты'
    )
    
    notes = models.TextField(blank=True, verbose_name='Примечания')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Доставка по подписке'
        verbose_name_plural = 'Доставки по подписке'
        ordering = ['-scheduled_date']
    
    def __str__(self):
        return f"{self.subscription} - {self.scheduled_date}"

