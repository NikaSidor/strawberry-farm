"""
Views for products app
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, Product, ProductReview
from .serializers import (
    CategorySerializer, ProductListSerializer,
    ProductDetailSerializer, ProductReviewSerializer
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для категорий"""
    queryset = Category.objects.filter(is_active=True, parent=None)
    serializer_class = CategorySerializer
    lookup_field = 'slug'


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для продуктов"""
    queryset = Product.objects.filter(is_active=True).select_related('category')
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_featured', 'is_new', 'is_organic', 'is_in_stock']
    search_fields = ['name', 'description', 'variety']
    ordering_fields = ['price', 'created_at', 'sales_count', 'name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductListSerializer
    
    def retrieve(self, request, *args, **kwargs):
        """Увеличить счетчик просмотров при получении продукта"""
        instance = self.get_object()
        instance.views_count += 1
        instance.save(update_fields=['views_count'])
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_review(self, request, slug=None):
        """Добавить отзыв о продукте"""
        product = self.get_object()
        
        # Проверка, покупал ли пользователь этот продукт
        from apps.orders.models import OrderItem
        has_purchased = OrderItem.objects.filter(
            order__user=request.user,
            product=product,
            order__status='delivered'
        ).exists()
        
        serializer = ProductReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(
            user=request.user,
            product=product,
            is_verified_purchase=has_purchased
        )
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def calculate_price(self, request):
        """Калькулятор цены с учетом скидок"""
        product_id = request.data.get('product_id')
        quantity = float(request.data.get('quantity', 1))
        
        try:
            product = Product.objects.get(id=product_id)
            base_price = float(product.price)
            discounted_price = float(product.get_discounted_price(quantity))
            discount_percentage = ((base_price - discounted_price) / base_price * 100) if base_price > discounted_price else 0
            
            return Response({
                'product_id': product.id,
                'product_name': product.name,
                'quantity': quantity,
                'unit': product.unit,
                'base_price': base_price,
                'discounted_price': discounted_price,
                'total_price': discounted_price * quantity,
                'discount_percentage': round(discount_percentage, 2),
                'savings': round((base_price - discounted_price) * quantity, 2)
            })
        except Product.DoesNotExist:
            return Response(
                {'error': 'Продукт не найден'},
                status=status.HTTP_404_NOT_FOUND
            )


class ProductReviewViewSet(viewsets.ModelViewSet):
    """ViewSet для отзывов"""
    queryset = ProductReview.objects.filter(is_approved=True)
    serializer_class = ProductReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        product_id = self.request.query_params.get('product')
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        return queryset

