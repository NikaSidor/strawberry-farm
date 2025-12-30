"""
Модели экскурсий "U-Pick" (собери сам)
"""
from django.db import models
from django.utils import timezone
from datetime import timedelta


class Tour(models.Model):
    """Экскурсии на ферму"""
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    short_description = models.CharField(
        max_length=300,
        blank=True,
        verbose_name='Краткое описание'
    )
    
    # Duration in minutes
    duration = models.IntegerField(verbose_name='Продолжительность (минуты)')
    
    # Pricing
    price_per_person = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Цена за человека'
    )
    child_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Цена для детей'
    )
    
    # Capacity
    max_participants = models.IntegerField(
        default=20,
        verbose_name='Максимум участников'
    )
    min_participants = models.IntegerField(
        default=1,
        verbose_name='Минимум участников'
    )
    
    # Images
    main_image = models.ImageField(
        upload_to='tours/',
        verbose_name='Основное изображение'
    )
    
    # What's included
    includes = models.TextField(
        blank=True,
        verbose_name='Что включено'
    )
    what_to_bring = models.TextField(
        blank=True,
        verbose_name='Что взять с собой'
    )
    
    # Status
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    is_seasonal = models.BooleanField(default=True, verbose_name='Сезонная')
    season_start = models.DateField(
        null=True,
        blank=True,
        verbose_name='Начало сезона'
    )
    season_end = models.DateField(
        null=True,
        blank=True,
        verbose_name='Конец сезона'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Экскурсия'
        verbose_name_plural = 'Экскурсии'
        ordering = ['title']
    
    def __str__(self):
        return self.title
    
    def is_available(self, date):
        """Проверить доступность экскурсии на дату"""
        if not self.is_active:
            return False
        
        if self.is_seasonal:
            if self.season_start and date < self.season_start:
                return False
            if self.season_end and date > self.season_end:
                return False
        
        return True


class TourSlot(models.Model):
    """Временные слоты для экскурсий"""
    WEEKDAY_CHOICES = [
        (0, 'Понедельник'),
        (1, 'Вторник'),
        (2, 'Среда'),
        (3, 'Четверг'),
        (4, 'Пятница'),
        (5, 'Суббота'),
        (6, 'Воскресенье'),
    ]
    
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='slots',
        verbose_name='Экскурсия'
    )
    
    # Schedule
    weekday = models.IntegerField(
        choices=WEEKDAY_CHOICES,
        verbose_name='День недели'
    )
    start_time = models.TimeField(verbose_name='Время начала')
    
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    class Meta:
        verbose_name = 'Временной слот'
        verbose_name_plural = 'Временные слоты'
        ordering = ['weekday', 'start_time']
        unique_together = ['tour', 'weekday', 'start_time']
    
    def __str__(self):
        return f"{self.tour.title} - {self.get_weekday_display()} {self.start_time}"


class TourBooking(models.Model):
    """Бронирования экскурсий"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает оплаты'),
        ('confirmed', 'Подтверждена'),
        ('cancelled', 'Отменена'),
        ('completed', 'Завершена'),
        ('no_show', 'Не явился'),
    ]
    
    tour = models.ForeignKey(
        Tour,
        on_delete=models.PROTECT,
        related_name='bookings',
        verbose_name='Экскурсия'
    )
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='tour_bookings',
        verbose_name='Пользователь'
    )
    
    # Date and time
    booking_date = models.DateField(verbose_name='Дата экскурсии')
    booking_time = models.TimeField(verbose_name='Время экскурсии')
    
    # Participants
    adults_count = models.IntegerField(default=1, verbose_name='Количество взрослых')
    children_count = models.IntegerField(default=0, verbose_name='Количество детей')
    
    # Pricing
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Общая стоимость'
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Статус'
    )
    
    # Payment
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
    
    # Contact info
    contact_phone = models.CharField(max_length=20, verbose_name='Контактный телефон')
    contact_email = models.EmailField(verbose_name='Email')
    
    # Notes
    customer_notes = models.TextField(
        blank=True,
        verbose_name='Комментарий клиента'
    )
    admin_notes = models.TextField(
        blank=True,
        verbose_name='Примечания администратора'
    )
    
    # Reminders
    reminder_sent = models.BooleanField(
        default=False,
        verbose_name='Напоминание отправлено'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Бронирование экскурсии'
        verbose_name_plural = 'Бронирования экскурсий'
        ordering = ['-booking_date', '-booking_time']
    
    def __str__(self):
        return f"{self.tour.title} - {self.booking_date} {self.booking_time}"
    
    def save(self, *args, **kwargs):
        # Calculate total price if not set
        if not self.total_price:
            self.total_price = (
                self.adults_count * self.tour.price_per_person +
                self.children_count * (self.tour.child_price or self.tour.price_per_person)
            )
        super().save(*args, **kwargs)
    
    def get_total_participants(self):
        """Получить общее количество участников"""
        return self.adults_count + self.children_count


class TourAvailability(models.Model):
    """Специальная доступность/недоступность для определенных дат"""
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='special_availability',
        verbose_name='Экскурсия'
    )
    
    date = models.DateField(verbose_name='Дата')
    is_available = models.BooleanField(
        default=True,
        verbose_name='Доступна'
    )
    reason = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Причина'
    )
    
    class Meta:
        verbose_name = 'Особая доступность'
        verbose_name_plural = 'Особая доступность'
        unique_together = ['tour', 'date']
    
    def __str__(self):
        status = 'Доступна' if self.is_available else 'Недоступна'
        return f"{self.tour.title} - {self.date} - {status}"

