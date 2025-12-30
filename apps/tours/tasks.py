"""
Celery tasks for tours app
"""
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import TourBooking


@shared_task
def send_tour_reminders():
    """
    Отправка напоминаний о предстоящих экскурсиях
    Запускается каждый день в 10:00
    """
    tomorrow = timezone.now().date() + timedelta(days=1)
    
    # Найти все бронирования на завтра, которым еще не отправлено напоминание
    bookings = TourBooking.objects.filter(
        booking_date=tomorrow,
        status='confirmed',
        reminder_sent=False
    )
    
    for booking in bookings:
        try:
            # Отправить email напоминание
            send_booking_reminder_email(booking)
            
            # Отправить SMS если включено
            if booking.user.sms_notifications:
                send_booking_reminder_sms(booking)
            
            # Отметить как отправленное
            booking.reminder_sent = True
            booking.save()
            
        except Exception as e:
            print(f"Ошибка отправки напоминания для бронирования {booking.id}: {str(e)}")


def send_booking_reminder_email(booking):
    """Отправить email напоминание о экскурсии"""
    from django.core.mail import send_mail
    from django.conf import settings
    
    subject = f"Напоминание: Экскурсия {booking.tour.title}"
    message = f"""
    Здравствуйте, {booking.user.get_full_name()}!
    
    Напоминаем о вашей экскурсии завтра:
    
    Экскурсия: {booking.tour.title}
    Дата: {booking.booking_date}
    Время: {booking.booking_time}
    Количество участников: {booking.get_total_participants()}
    
    Что взять с собой:
    {booking.tour.what_to_bring}
    
    Ждем вас!
    Команда Премиум ягоды
    """
    
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [booking.contact_email],
        fail_silently=False,
    )


def send_booking_reminder_sms(booking):
    """Отправить SMS напоминание о экскурсии"""
    # Здесь должна быть интеграция с SMS-провайдером
    print(f"SMS напоминание отправлено на {booking.contact_phone}")

