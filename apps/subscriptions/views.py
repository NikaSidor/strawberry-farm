"""
Views for subscriptions app
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from .models import SubscriptionPlan, Subscription, SubscriptionDelivery
from .serializers import (
    SubscriptionPlanSerializer,
    SubscriptionSerializer,
    SubscriptionDeliverySerializer
)


class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для планов подписки"""
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer


class SubscriptionViewSet(viewsets.ModelViewSet):
    """ViewSet для управления подписками"""
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Создать новую подписку"""
        plan = SubscriptionPlan.objects.get(id=serializer.validated_data['plan_id'])
        start_date = timezone.now().date()
        
        # Рассчитать дату первой доставки (через 2 дня)
        next_delivery = start_date + relativedelta(days=2)
        
        serializer.save(
            user=self.request.user,
            plan=plan,
            start_date=start_date,
            next_delivery_date=next_delivery,
            status='active'
        )
    
    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        """Приостановить подписку"""
        subscription = self.get_object()
        subscription.pause()
        return Response({
            'status': 'success',
            'message': 'Подписка приостановлена'
        })
    
    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        """Возобновить подписку"""
        subscription = self.get_object()
        subscription.resume()
        return Response({
            'status': 'success',
            'message': 'Подписка возобновлена',
            'next_delivery_date': subscription.next_delivery_date
        })
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Отменить подписку"""
        subscription = self.get_object()
        subscription.cancel()
        return Response({
            'status': 'success',
            'message': 'Подписка отменена'
        })
    
    @action(detail=True, methods=['get'])
    def deliveries(self, request, pk=None):
        """Получить историю доставок по подписке"""
        subscription = self.get_object()
        deliveries = subscription.deliveries.all()
        serializer = SubscriptionDeliverySerializer(deliveries, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def skip_next_delivery(self, request, pk=None):
        """Пропустить следующую доставку"""
        subscription = self.get_object()
        
        # Создать запись о пропущенной доставке
        SubscriptionDelivery.objects.create(
            subscription=subscription,
            scheduled_date=subscription.next_delivery_date,
            status='skipped',
            amount_charged=0,
            payment_status='skipped',
            notes='Пропущено по запросу клиента'
        )
        
        # Обновить дату следующей доставки
        subscription.next_delivery_date = subscription.calculate_next_delivery_date()
        subscription.save()
        
        return Response({
            'status': 'success',
            'message': 'Следующая доставка пропущена',
            'next_delivery_date': subscription.next_delivery_date
        })

