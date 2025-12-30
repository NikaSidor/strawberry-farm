"""
Serializers for products app
"""
from rest_framework import serializers
from .models import Category, Product, ProductImage, BulkDiscount, ProductReview


class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'image',
            'parent', 'children', 'order', 'is_active',
            'meta_title', 'meta_description'
        ]
    
    def get_children(self, obj):
        if obj.children.exists():
            return CategorySerializer(obj.children.filter(is_active=True), many=True).data
        return []


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'order']


class BulkDiscountSerializer(serializers.ModelSerializer):
    class Meta:
        model = BulkDiscount
        fields = ['id', 'min_quantity', 'discount_percentage']


class ProductReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = ProductReview
        fields = [
            'id', 'user', 'user_name', 'rating', 'title',
            'comment', 'is_verified_purchase', 'created_at'
        ]
        read_only_fields = ['user', 'is_verified_purchase', 'created_at']


class ProductListSerializer(serializers.ModelSerializer):
    """Упрощенный serializer для списка продуктов"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'category', 'category_name',
            'short_description', 'price', 'unit', 'is_in_stock',
            'main_image', 'is_featured', 'is_new', 'is_organic'
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """Детальный serializer для отдельного продукта"""
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    bulk_discounts = BulkDiscountSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()
    reviews_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'category', 'description',
            'short_description', 'price', 'unit', 'stock_quantity',
            'is_in_stock', 'main_image', 'images', 'is_organic',
            'harvest_date', 'variety', 'is_featured', 'is_new',
            'bulk_discounts', 'reviews', 'average_rating',
            'reviews_count', 'views_count', 'sales_count',
            'meta_title', 'meta_description'
        ]
    
    def get_average_rating(self, obj):
        approved_reviews = obj.reviews.filter(is_approved=True)
        if approved_reviews.exists():
            return sum(r.rating for r in approved_reviews) / approved_reviews.count()
        return 0
    
    def get_reviews_count(self, obj):
        return obj.reviews.filter(is_approved=True).count()

