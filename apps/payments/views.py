"""
Views for payments app
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.conf import settings
from django.utils import timezone
import stripe
import uuid

from .models import Payment
from .serializers import PaymentSerializer

stripe.api_key = settings.STRIPE_SECRET_KEY


class PaymentViewSet(viewsets.ModelViewSet):
    """ViewSet для платежей"""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Payment.objects.all()
        return Payment.objects.filter(user=user)
    
    @action(detail=False, methods=['post'])
    def create_payment_intent(self, request):
        """Создать Stripe Payment Intent"""
        from apps.orders.models import Order
        from apps.subscriptions.models import Subscription
        from apps.tours.models import TourBooking
        
        payment_type = request.data.get('payment_type')
        object_id = request.data.get('object_id')
        
        # Получить объект и сумму
        if payment_type == 'order':
            obj = Order.objects.get(id=object_id, user=request.user)
            amount = obj.total
            description = f"Оплата заказа #{obj.order_number}"
        elif payment_type == 'subscription':
            obj = Subscription.objects.get(id=object_id, user=request.user)
            amount = obj.plan.price
            description = f"Оплата подписки: {obj.plan.name}"
        elif payment_type == 'tour':
            obj = TourBooking.objects.get(id=object_id, user=request.user)
            amount = obj.total_price
            description = f"Оплата экскурсии: {obj.tour.title}"
        else:
            return Response(
                {'error': 'Неверный тип платежа'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Создать Payment Intent в Stripe
            intent = stripe.PaymentIntent.create(
                amount=int(float(amount) * 100),  # В копейках
                currency='rub',
                description=description,
                metadata={
                    'payment_type': payment_type,
                    'object_id': object_id,
                    'user_id': request.user.id
                }
            )
            
            # Создать запись о платеже
            payment = Payment.objects.create(
                payment_id=str(uuid.uuid4()),
                stripe_payment_intent_id=intent.id,
                user=request.user,
                payment_type=payment_type,
                amount=amount,
                description=description,
                status='pending',
                **{
                    'order': obj if payment_type == 'order' else None,
                    'subscription': obj if payment_type == 'subscription' else None,
                    'tour_booking': obj if payment_type == 'tour' else None,
                }
            )
            
            return Response({
                'client_secret': intent.client_secret,
                'payment_id': payment.payment_id,
                'publishable_key': settings.STRIPE_PUBLIC_KEY
            })
        
        except stripe.error.StripeError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['post'])
    def webhook(self, request):
        """Webhook для обработки событий Stripe"""
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        except stripe.error.SignatureVerificationError:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        
        # Обработать событие
        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            handle_successful_payment(payment_intent)
        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            handle_failed_payment(payment_intent)
        
        return Response({'status': 'success'})


def handle_successful_payment(payment_intent):
    """Обработать успешный платеж"""
    try:
        payment = Payment.objects.get(
            stripe_payment_intent_id=payment_intent.id
        )
        
        payment.status = 'succeeded'
        payment.completed_at = timezone.now()
        payment.save()
        
        # Обновить статус связанного объекта
        if payment.order:
            payment.order.payment_status = 'paid'
            payment.order.paid_at = timezone.now()
            payment.order.status = 'processing'
            payment.order.save()
        
        elif payment.subscription:
            payment.subscription.status = 'active'
            payment.subscription.save()
        
        elif payment.tour_booking:
            payment.tour_booking.payment_status = 'paid'
            payment.tour_booking.paid_at = timezone.now()
            payment.tour_booking.status = 'confirmed'
            payment.tour_booking.save()
        
        print(f"Платеж {payment.payment_id} успешно обработан")
    
    except Payment.DoesNotExist:
        print(f"Платеж с intent ID {payment_intent.id} не найден")


def handle_failed_payment(payment_intent):
    """Обработать неудачный платеж"""
    try:
        payment = Payment.objects.get(
            stripe_payment_intent_id=payment_intent.id
        )
        
        payment.status = 'failed'
        payment.save()
        
        print(f"Платеж {payment.payment_id} не прошел")
    
    except Payment.DoesNotExist:
        print(f"Платеж с intent ID {payment_intent.id} не найден")

