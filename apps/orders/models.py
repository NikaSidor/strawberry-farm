"""
Модели заказов
"""
from django.db import models
from django.utils import timezone
import uuid


class Order(models.Model):
    """Заказы"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает оплаты'),
        ('paid', 'Оплачен'),
        ('processing', 'В обработке'),
        ('shipped', 'Отправлен'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменен'),
        ('refunded', 'Возвращен'),
    ]
    
    ORDER_TYPE_CHOICES = [
        ('retail', 'Розничный'),
        ('b2b', 'B2B'),
        ('subscription', 'Подписка'),
    ]
    
    # Unique order number
    order_number = models.CharField(
        max_length=50,
        unique=True,
        default=uuid.uuid4,
        verbose_name='Номер заказа'
    )
    
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='Пользователь'
    )
    
    order_type = models.CharField(
        max_length=20,
        choices=ORDER_TYPE_CHOICES,
        default='retail',
        verbose_name='Тип заказа'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Статус'
    )
    
    # Delivery
    delivery_address = models.ForeignKey(
        'users.DeliveryAddress',
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Адрес доставки'
    )
    delivery_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата доставки'
    )
    delivery_time_slot = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Временной слот доставки'
    )
    
    # Pricing
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Подытог'
    )
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Сумма скидки'
    )
    delivery_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Стоимость доставки'
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Итого'
    )
    
    # Payment
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Способ оплаты'
    )
    payment_status = models.CharField(
        max_length=50,
        default='pending',
        verbose_name='Статус оплаты'
    )
    paid_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата оплаты'
    )
    
    # Notes
    customer_notes = models.TextField(
        blank=True,
        verbose_name='Комментарий клиента'
    )
    admin_notes = models.TextField(
        blank=True,
        verbose_name='Примечания администратора'
    )
    
    # 1C Integration
    one_c_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='ID в 1С'
    )
    synced_with_1c = models.BooleanField(
        default=False,
        verbose_name='Синхронизирован с 1С'
    )
    last_sync_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Последняя синхронизация'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Заказ #{self.order_number}"
    
    def calculate_totals(self):
        """Пересчитать итоговые суммы"""
        self.subtotal = sum(item.total_price for item in self.items.all())
        self.total = self.subtotal - self.discount_amount + self.delivery_cost
        self.save()


class OrderItem(models.Model):
    """Позиции заказа"""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Заказ'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.PROTECT,
        verbose_name='Продукт'
    )
    
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Количество'
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Цена за единицу'
    )
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Общая стоимость'
    )
    
    # Snapshot of product info at order time
    product_name = models.CharField(
        max_length=200,
        verbose_name='Название продукта'
    )
    product_unit = models.CharField(
        max_length=10,
        verbose_name='Единица измерения'
    )
    
    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
    
    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        # Calculate total price
        self.total_price = self.unit_price * self.quantity
        
        # Save product snapshot
        if not self.product_name:
            self.product_name = self.product.name
            self.product_unit = self.product.unit
        
        super().save(*args, **kwargs)
        
        # Update order totals
        self.order.calculate_totals()


class Cart(models.Model):
    """Корзина покупок"""
    user = models.OneToOneField(
        'users.User',
        on_delete=models.CASCADE,
        related_name='cart',
        verbose_name='Пользователь'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Корзина'
        verbose_name_plural = 'Корзины'
    
    def __str__(self):
        return f"Корзина {self.user.username}"
    
    def get_total(self):
        """Получить итоговую сумму корзины"""
        return sum(item.get_total_price() for item in self.items.all())
    
    def clear(self):
        """Очистить корзину"""
        self.items.all().delete()


class CartItem(models.Model):
    """Позиции в корзине"""
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Корзина'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        verbose_name='Продукт'
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Количество'
    )
    added_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    
    class Meta:
        verbose_name = 'Позиция в корзине'
        verbose_name_plural = 'Позиции в корзине'
        unique_together = ['cart', 'product']
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def get_total_price(self):
        """Получить итоговую цену с учетом скидок"""
        return float(self.product.get_discounted_price(self.quantity) * self.quantity)

