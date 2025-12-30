"""
Celery tasks for CRM app
"""
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail
from django.conf import settings
from .models import B2BClient, AutomatedOffer, OfferSent


@shared_task
def send_automated_b2b_offers():
    """
    Отправка автоматических предложений B2B клиентам
    Запускается каждый понедельник в 9:00
    """
    active_offers = AutomatedOffer.objects.filter(is_active=True)
    
    for offer in active_offers:
        if offer.trigger_type == 'inactive':
            send_inactive_client_offers(offer)
        elif offer.trigger_type == 'high_volume':
            send_high_volume_offers(offer)
        elif offer.trigger_type == 'seasonal':
            send_seasonal_offers(offer)
        elif offer.trigger_type == 'new_product':
            send_new_product_offers(offer)


def send_inactive_client_offers(offer):
    """Отправить предложения неактивным клиентам"""
    cutoff_date = timezone.now().date() - timedelta(days=offer.inactive_days)
    
    inactive_clients = B2BClient.objects.filter(
        status='active',
        last_order_date__lt=cutoff_date
    ).exclude(
        offers_received__offer=offer,
        offers_received__sent_at__gte=timezone.now() - timedelta(days=30)
    )
    
    for client in inactive_clients:
        send_offer_email(client, offer)
        
        # Записать отправку
        OfferSent.objects.create(
            client=client,
            offer=offer
        )


def send_high_volume_offers(offer):
    """Отправить предложения клиентам с большим объемом заказов"""
    if not offer.minimum_order_value:
        return
    
    high_volume_clients = B2BClient.objects.filter(
        status__in=['active', 'vip'],
        average_order_value__gte=offer.minimum_order_value
    ).exclude(
        offers_received__offer=offer,
        offers_received__sent_at__gte=timezone.now() - timedelta(days=30)
    )
    
    for client in high_volume_clients:
        send_offer_email(client, offer)
        
        OfferSent.objects.create(
            client=client,
            offer=offer
        )


def send_seasonal_offers(offer):
    """Отправить сезонные предложения"""
    active_clients = B2BClient.objects.filter(
        status__in=['active', 'vip']
    ).exclude(
        offers_received__offer=offer,
        offers_received__sent_at__gte=timezone.now() - timedelta(days=30)
    )
    
    for client in active_clients:
        send_offer_email(client, offer)
        
        OfferSent.objects.create(
            client=client,
            offer=offer
        )


def send_new_product_offers(offer):
    """Отправить предложения о новых продуктах"""
    active_clients = B2BClient.objects.filter(
        status__in=['active', 'vip']
    )
    
    for client in active_clients:
        send_offer_email(client, offer)
        
        OfferSent.objects.create(
            client=client,
            offer=offer
        )


def send_offer_email(client, offer):
    """Отправить email с предложением"""
    subject = offer.name
    
    # Персонализировать шаблон
    message = offer.email_template.format(
        company_name=client.user.company_name,
        contact_person=client.contact_person,
        discount=offer.discount_percentage
    )
    
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [client.user.email],
        fail_silently=False,
    )
    
    print(f"Предложение '{offer.name}' отправлено клиенту {client.user.company_name}")

