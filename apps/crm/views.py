"""
Views for CRM app
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone
from .models import B2BClient, AutomatedOffer, OfferSent, ClientNote
from .serializers import (
    B2BClientSerializer, ClientNoteSerializer,
    AutomatedOfferSerializer, OfferSentSerializer
)


class B2BClientViewSet(viewsets.ModelViewSet):
    """ViewSet для B2B клиентов"""
    queryset = B2BClient.objects.all()
    serializer_class = B2BClientSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Админы видят всех клиентов
        if user.is_staff:
            return B2BClient.objects.all()
        
        # Менеджеры видят своих клиентов
        if hasattr(user, 'managed_clients'):
            return B2BClient.objects.filter(account_manager=user)
        
        # B2B клиенты видят только свой профиль
        if hasattr(user, 'b2b_profile'):
            return B2BClient.objects.filter(user=user)
        
        return B2BClient.objects.none()
    
    @action(detail=True, methods=['get'])
    def order_history(self, request, pk=None):
        """Получить историю заказов клиента"""
        client = self.get_object()
        
        from apps.orders.models import Order
        from apps.orders.serializers import OrderSerializer
        
        orders = Order.objects.filter(user=client.user)
        serializer = OrderSerializer(orders, many=True)
        
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """Добавить заметку о клиенте"""
        client = self.get_object()
        
        serializer = ClientNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(client=client, author=request.user)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def notes(self, request, pk=None):
        """Получить все заметки о клиенте"""
        client = self.get_object()
        notes = client.client_notes.all()
        serializer = ClientNoteSerializer(notes, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def update_statistics(self, request, pk=None):
        """Обновить статистику клиента"""
        client = self.get_object()
        client.update_statistics()
        serializer = self.get_serializer(client)
        return Response(serializer.data)


class AutomatedOfferViewSet(viewsets.ModelViewSet):
    """ViewSet для автоматических предложений"""
    queryset = AutomatedOffer.objects.all()
    serializer_class = AutomatedOfferSerializer
    permission_classes = [IsAdminUser]


class OfferSentViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для истории отправленных предложений"""
    queryset = OfferSent.objects.all()
    serializer_class = OfferSentSerializer
    permission_classes = [IsAdminUser]
    
    @action(detail=True, methods=['post'])
    def mark_opened(self, request, pk=None):
        """Отметить предложение как открытое"""
        offer_sent = self.get_object()
        
        if not offer_sent.opened_at:
            offer_sent.opened_at = timezone.now()
            offer_sent.save()
        
        return Response({'status': 'success'})
    
    @action(detail=True, methods=['post'])
    def mark_converted(self, request, pk=None):
        """Отметить предложение как конвертированное"""
        offer_sent = self.get_object()
        
        offer_sent.converted = True
        offer_sent.conversion_date = timezone.now()
        offer_sent.save()
        
        return Response({'status': 'success'})

