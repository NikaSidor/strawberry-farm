"""
Celery configuration for Strawberry Farm project.
"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('strawberry_farm')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Periodic tasks
app.conf.beat_schedule = {
    'process-recurring-subscriptions': {
        'task': 'apps.subscriptions.tasks.process_recurring_payments',
        'schedule': crontab(hour=2, minute=0),  # Каждый день в 2:00
    },
    'send-tour-reminders': {
        'task': 'apps.tours.tasks.send_tour_reminders',
        'schedule': crontab(hour=10, minute=0),  # Каждый день в 10:00
    },
    'sync-with-1c': {
        'task': 'apps.orders.tasks.sync_orders_with_1c',
        'schedule': crontab(minute='*/30'),  # Каждые 30 минут
    },
    'send-b2b-offers': {
        'task': 'apps.crm.tasks.send_automated_b2b_offers',
        'schedule': crontab(day_of_week='monday', hour=9, minute=0),  # Понедельник в 9:00
    },
}

