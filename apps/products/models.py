"""
Модели продуктов и каталога
"""
from django.db import models
from django.utils.text import slugify
from decimal import Decimal


class Category(models.Model):
    """Категории продуктов"""
    name = models.CharField(max_length=100, verbose_name='Название')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='URL')
    description = models.TextField(blank=True, verbose_name='Описание')
    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        null=True,
        verbose_name='Изображение'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='Родительская категория'
    )
    order = models.IntegerField(default=0, verbose_name='Порядок сортировки')
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    
    # SEO
    meta_title = models.CharField(max_length=200, blank=True, verbose_name='SEO заголовок')
    meta_description = models.TextField(blank=True, verbose_name='SEO описание')
    meta_keywords = models.CharField(max_length=255, blank=True, verbose_name='SEO ключевые слова')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """Продукты (клубника и сопутствующие товары)"""
    UNIT_CHOICES = [
        ('kg', 'Килограмм'),
        ('g', 'Грамм'),
        ('piece', 'Штука'),
        ('box', 'Коробка'),
    ]
    
    name = models.CharField(max_length=200, verbose_name='Название')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='URL')
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='products',
        verbose_name='Категория'
    )
    
    description = models.TextField(verbose_name='Описание')
    short_description = models.CharField(
        max_length=300,
        blank=True,
        verbose_name='Краткое описание'
    )
    
    # Pricing
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Цена'
    )
    unit = models.CharField(
        max_length=10,
        choices=UNIT_CHOICES,
        default='kg',
        verbose_name='Единица измерения'
    )
    
    # Stock
    stock_quantity = models.IntegerField(default=0, verbose_name='Количество на складе')
    is_in_stock = models.BooleanField(default=True, verbose_name='В наличии')
    low_stock_threshold = models.IntegerField(default=10, verbose_name='Порог низкого запаса')
    
    # Images
    main_image = models.ImageField(
        upload_to='products/',
        verbose_name='Основное изображение'
    )
    
    # Features
    is_organic = models.BooleanField(default=True, verbose_name='Органическая')
    harvest_date = models.DateField(null=True, blank=True, verbose_name='Дата сбора')
    variety = models.CharField(max_length=100, blank=True, verbose_name='Сорт')
    
    # Status
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    is_featured = models.BooleanField(default=False, verbose_name='Рекомендуемый')
    is_new = models.BooleanField(default=False, verbose_name='Новинка')
    
    # SEO
    meta_title = models.CharField(max_length=200, blank=True, verbose_name='SEO заголовок')
    meta_description = models.TextField(blank=True, verbose_name='SEO описание')
    meta_keywords = models.CharField(max_length=255, blank=True, verbose_name='SEO ключевые слова')
    
    # Stats
    views_count = models.IntegerField(default=0, verbose_name='Просмотры')
    sales_count = models.IntegerField(default=0, verbose_name='Продажи')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active', 'is_in_stock']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_discounted_price(self, quantity=1):
        """Рассчитать цену со скидкой на основе количества"""
        discounts = BulkDiscount.objects.filter(
            product=self,
            min_quantity__lte=quantity
        ).order_by('-min_quantity').first()
        
        if discounts:
            return self.price * (1 - discounts.discount_percentage / 100)
        return self.price


class ProductImage(models.Model):
    """Дополнительные изображения продукта"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Продукт'
    )
    image = models.ImageField(upload_to='products/', verbose_name='Изображение')
    alt_text = models.CharField(max_length=200, blank=True, verbose_name='Alt текст')
    order = models.IntegerField(default=0, verbose_name='Порядок')
    
    class Meta:
        verbose_name = 'Изображение продукта'
        verbose_name_plural = 'Изображения продукта'
        ordering = ['order']
    
    def __str__(self):
        return f"{self.product.name} - Изображение {self.order}"


class BulkDiscount(models.Model):
    """Скидки для оптовых покупателей"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='bulk_discounts',
        verbose_name='Продукт'
    )
    min_quantity = models.IntegerField(verbose_name='Минимальное количество')
    discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name='Процент скидки'
    )
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    
    class Meta:
        verbose_name = 'Оптовая скидка'
        verbose_name_plural = 'Оптовые скидки'
        ordering = ['product', 'min_quantity']
        unique_together = ['product', 'min_quantity']
    
    def __str__(self):
        return f"{self.product.name} - от {self.min_quantity} {self.product.unit} - {self.discount_percentage}%"


class ProductReview(models.Model):
    """Отзывы о продуктах"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Продукт'
    )
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='product_reviews',
        verbose_name='Пользователь'
    )
    rating = models.IntegerField(
        choices=[(i, i) for i in range(1, 6)],
        verbose_name='Оценка'
    )
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    comment = models.TextField(verbose_name='Комментарий')
    
    is_verified_purchase = models.BooleanField(
        default=False,
        verbose_name='Проверенная покупка'
    )
    is_approved = models.BooleanField(default=False, verbose_name='Одобрен')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Отзыв о продукте'
        verbose_name_plural = 'Отзывы о продуктах'
        ordering = ['-created_at']
        unique_together = ['product', 'user']
    
    def __str__(self):
        return f"{self.product.name} - {self.user.username} - {self.rating}★"

