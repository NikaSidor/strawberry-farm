"""
Модели платежей
"""
from django.db import models


class Payment(models.Model):
    """Платежи"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('processing', 'В обработке'),
        ('succeeded', 'Успешно'),
        ('failed', 'Неудачно'),
        ('refunded', 'Возвращено'),
        ('cancelled', 'Отменено'),
    ]
    
    PAYMENT_TYPE_CHOICES = [
        ('order', 'Заказ'),
        ('subscription', 'Подписка'),
        ('tour', 'Экскурсия'),
    ]
    
    # Payment info
    payment_id = models.CharField(
        max_length=255,
        unique=True,
        verbose_name='ID платежа'
    )
    stripe_payment_intent_id = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Stripe Payment Intent ID'
    )
    
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Пользователь'
    )
    
    # Related objects
    payment_type = models.CharField(
        max_length=20,
        choices=PAYMENT_TYPE_CHOICES,
        verbose_name='Тип платежа'
    )
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name='Заказ'
    )
    subscription = models.ForeignKey(
        'subscriptions.Subscription',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name='Подписка'
    )
    tour_booking = models.ForeignKey(
        'tours.TourBooking',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name='Бронирование экскурсии'
    )
    
    # Amount
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Сумма'
    )
    currency = models.CharField(
        max_length=3,
        default='RUB',
        verbose_name='Валюта'
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Статус'
    )
    
    # Metadata
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Способ оплаты'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата завершения'
    )
    
    class Meta:
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['payment_id']),
            models.Index(fields=['stripe_payment_intent_id']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Платеж {self.payment_id} - {self.amount} {self.currency}"

