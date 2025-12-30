"""
Celery tasks for orders app
"""
from celery import shared_task
from django.conf import settings
from django.utils import timezone
import requests
import xmltodict
from .models import Order


@shared_task
def sync_orders_with_1c():
    """
    Синхронизация заказов с 1С
    Запускается каждые 30 минут
    """
    # Найти заказы, которые нужно синхронизировать
    orders = Order.objects.filter(
        synced_with_1c=False,
        status__in=['paid', 'processing']
    )
    
    for order in orders:
        try:
            sync_order_with_1c(order)
        except Exception as e:
            print(f"Ошибка синхронизации заказа {order.order_number}: {str(e)}")


def sync_order_with_1c(order):
    """Синхронизировать один заказ с 1С"""
    if not settings.ONE_C_API_URL or not settings.ONE_C_API_KEY:
        return
    
    # Подготовить данные заказа для 1С
    order_data = {
        'order': {
            'external_id': str(order.order_number),
            'date': order.created_at.isoformat(),
            'customer': {
                'name': order.user.get_full_name(),
                'email': order.user.email,
                'phone': order.user.phone,
            },
            'items': [
                {
                    'product_name': item.product_name,
                    'quantity': str(item.quantity),
                    'price': str(item.unit_price),
                    'total': str(item.total_price),
                }
                for item in order.items.all()
            ],
            'total': str(order.total),
            'status': order.status,
        }
    }
    
    # Преобразовать в XML
    xml_data = xmltodict.unparse(order_data)
    
    # Отправить в 1С
    response = requests.post(
        f"{settings.ONE_C_API_URL}/orders",
        data=xml_data,
        headers={
            'Content-Type': 'application/xml',
            'Authorization': f'Bearer {settings.ONE_C_API_KEY}'
        },
        timeout=30
    )
    
    if response.status_code == 200:
        response_data = xmltodict.parse(response.content)
        order.one_c_id = response_data.get('order_id')
        order.synced_with_1c = True
        order.last_sync_at = timezone.now()
        order.save()
        
        print(f"Заказ {order.order_number} успешно синхронизирован с 1С")
    else:
        raise Exception(f"Ошибка API 1С: {response.status_code}")

