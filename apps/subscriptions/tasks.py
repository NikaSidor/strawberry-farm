"""
Celery tasks for subscriptions app
"""
from celery import shared_task
from django.utils import timezone
from .models import Subscription, SubscriptionDelivery


@shared_task
def process_recurring_payments():
    """
    Обработка регулярных платежей по подпискам
    Запускается каждый день в 2:00
    """
    today = timezone.now().date()
    
    # Найти все подписки, у которых сегодня день доставки
    due_subscriptions = Subscription.objects.filter(
        status='active',
        next_delivery_date=today
    )
    
    for subscription in due_subscriptions:
        try:
            # Создать доставку
            delivery = SubscriptionDelivery.objects.create(
                subscription=subscription,
                scheduled_date=today,
                amount_charged=subscription.plan.price,
                status='scheduled',
                payment_status='pending'
            )
            
            # Здесь должна быть интеграция с платежной системой (Stripe)
            # process_payment(subscription, delivery)
            
            # Обновить дату следующей доставки
            subscription.next_delivery_date = subscription.calculate_next_delivery_date()
            subscription.save()
            
            # Отправить уведомление пользователю
            send_delivery_notification.delay(delivery.id)
            
        except Exception as e:
            print(f"Ошибка обработки подписки {subscription.id}: {str(e)}")


@shared_task
def send_delivery_notification(delivery_id):
    """Отправить уведомление о доставке"""
    try:
        delivery = SubscriptionDelivery.objects.get(id=delivery_id)
        # Здесь должна быть отправка email/sms
        print(f"Уведомление отправлено для доставки {delivery_id}")
    except SubscriptionDelivery.DoesNotExist:
        pass

