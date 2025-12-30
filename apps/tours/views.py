"""
Views for tours app
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Sum, Q
from .models import Tour, TourBooking, TourAvailability
from .serializers import TourSerializer, TourBookingSerializer


class TourViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для экскурсий"""
    queryset = Tour.objects.filter(is_active=True)
    serializer_class = TourSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        """Получить доступность экскурсии на месяц"""
        tour = self.get_object()
        
        # Получить дату начала (по умолчанию - сегодня)
        start_date_str = request.query_params.get('start_date')
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        else:
            start_date = timezone.now().date()
        
        # Проверить доступность на 30 дней вперед
        availability = []
        for i in range(30):
            date = start_date + timedelta(days=i)
            
            # Проверить базовую доступность
            is_available = tour.is_available(date)
            
            # Проверить специальную доступность
            special = TourAvailability.objects.filter(
                tour=tour,
                date=date
            ).first()
            
            if special:
                is_available = special.is_available
            
            # Проверить, есть ли свободные места
            if is_available:
                # Получить слоты для этого дня недели
                slots = tour.slots.filter(
                    weekday=date.weekday(),
                    is_active=True
                )
                
                slots_info = []
                for slot in slots:
                    # Подсчитать забронированных участников
                    booked = TourBooking.objects.filter(
                        tour=tour,
                        booking_date=date,
                        booking_time=slot.start_time,
                        status__in=['pending', 'confirmed']
                    ).aggregate(
                        total=Sum('adults_count') + Sum('children_count')
                    )['total'] or 0
                    
                    available_spots = tour.max_participants - booked
                    
                    slots_info.append({
                        'time': slot.start_time.strftime('%H:%M'),
                        'available_spots': available_spots,
                        'is_available': available_spots > 0
                    })
                
                availability.append({
                    'date': date.isoformat(),
                    'is_available': any(s['is_available'] for s in slots_info),
                    'slots': slots_info
                })
            else:
                availability.append({
                    'date': date.isoformat(),
                    'is_available': False,
                    'reason': special.reason if special else 'Недоступно'
                })
        
        return Response(availability)


class TourBookingViewSet(viewsets.ModelViewSet):
    """ViewSet для бронирований экскурсий"""
    queryset = TourBooking.objects.all()
    serializer_class = TourBookingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return TourBooking.objects.all()
        return TourBooking.objects.filter(user=user)
    
    def perform_create(self, serializer):
        """Создать бронирование"""
        tour = Tour.objects.get(id=serializer.validated_data['tour_id'])
        booking_date = serializer.validated_data['booking_date']
        booking_time = serializer.validated_data['booking_time']
        
        # Проверить доступность
        if not tour.is_available(booking_date):
            raise serializers.ValidationError({
                'booking_date': 'Экскурсия недоступна на эту дату'
            })
        
        # Проверить, есть ли свободные места
        total_participants = (
            serializer.validated_data['adults_count'] +
            serializer.validated_data['children_count']
        )
        
        booked = TourBooking.objects.filter(
            tour=tour,
            booking_date=booking_date,
            booking_time=booking_time,
            status__in=['pending', 'confirmed']
        ).aggregate(
            total=Sum('adults_count') + Sum('children_count')
        )['total'] or 0
        
        available_spots = tour.max_participants - booked
        
        if total_participants > available_spots:
            raise serializers.ValidationError({
                'adults_count': f'Недостаточно мест. Доступно: {available_spots}'
            })
        
        serializer.save(
            user=self.request.user,
            tour=tour,
            status='pending'
        )
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Отменить бронирование"""
        booking = self.get_object()
        
        if booking.status == 'completed':
            return Response(
                {'error': 'Невозможно отменить завершенную экскурсию'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'cancelled'
        booking.save()
        
        return Response({
            'status': 'success',
            'message': 'Бронирование отменено'
        })

