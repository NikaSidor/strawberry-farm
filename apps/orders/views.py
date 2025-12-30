"""
Views for orders app
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Order, OrderItem, Cart, CartItem
from .serializers import (
    OrderSerializer, CartSerializer, CartItemSerializer
)
from apps.products.models import Product


class OrderViewSet(viewsets.ModelViewSet):
    """ViewSet для заказов"""
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.all()
        return Order.objects.filter(user=user)
    
    def perform_create(self, serializer):
        """Создать заказ из корзины"""
        user = self.request.user
        cart = Cart.objects.get(user=user)
        
        # Создать заказ
        order = serializer.save(
            user=user,
            order_type='b2b' if user.user_type == 'b2b' else 'retail'
        )
        
        # Создать позиции заказа из корзины
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                unit_price=cart_item.product.get_discounted_price(cart_item.quantity)
            )
        
        # Очистить корзину
        cart.clear()
        
        # Пересчитать итоги
        order.calculate_totals()
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Отменить заказ"""
        order = self.get_object()
        
        if order.status in ['delivered', 'cancelled']:
            return Response(
                {'error': 'Невозможно отменить этот заказ'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = 'cancelled'
        order.save()
        
        return Response({'status': 'success', 'message': 'Заказ отменен'})


class CartViewSet(viewsets.ViewSet):
    """ViewSet для корзины"""
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """Получить корзину пользователя"""
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def add_item(self, request):
        """Добавить товар в корзину"""
        cart, created = Cart.objects.get_or_create(user=request.user)
        product_id = request.data.get('product_id')
        quantity = float(request.data.get('quantity', 1))
        
        try:
            product = Product.objects.get(id=product_id, is_active=True)
            
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity}
            )
            
            if not created:
                cart_item.quantity += quantity
                cart_item.save()
            
            return Response({
                'status': 'success',
                'message': 'Товар добавлен в корзину'
            })
        
        except Product.DoesNotExist:
            return Response(
                {'error': 'Продукт не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def update_item(self, request):
        """Обновить количество товара в корзине"""
        cart = Cart.objects.get(user=request.user)
        item_id = request.data.get('item_id')
        quantity = float(request.data.get('quantity'))
        
        try:
            cart_item = CartItem.objects.get(id=item_id, cart=cart)
            
            if quantity <= 0:
                cart_item.delete()
                message = 'Товар удален из корзины'
            else:
                cart_item.quantity = quantity
                cart_item.save()
                message = 'Количество обновлено'
            
            return Response({'status': 'success', 'message': message})
        
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Товар не найден в корзине'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def remove_item(self, request):
        """Удалить товар из корзины"""
        cart = Cart.objects.get(user=request.user)
        item_id = request.data.get('item_id')
        
        try:
            cart_item = CartItem.objects.get(id=item_id, cart=cart)
            cart_item.delete()
            return Response({
                'status': 'success',
                'message': 'Товар удален из корзины'
            })
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Товар не найден в корзине'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def clear(self, request):
        """Очистить корзину"""
        cart = Cart.objects.get(user=request.user)
        cart.clear()
        return Response({
            'status': 'success',
            'message': 'Корзина очищена'
        })

