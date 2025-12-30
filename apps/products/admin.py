"""
Admin configuration for products app
"""
from django.contrib import admin
from .models import Category, Product, ProductImage, BulkDiscount, ProductReview


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class BulkDiscountInline(admin.TabularInline):
    model = BulkDiscount
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'category', 'price', 'unit',
        'stock_quantity', 'is_in_stock', 'is_featured',
        'sales_count', 'created_at'
    ]
    list_filter = [
        'category', 'is_active', 'is_in_stock',
        'is_featured', 'is_new', 'is_organic', 'created_at'
    ]
    search_fields = ['name', 'description', 'variety']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, BulkDiscountInline]
    readonly_fields = ['views_count', 'sales_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'category', 'description', 'short_description')
        }),
        ('Цены и наличие', {
            'fields': ('price', 'unit', 'stock_quantity', 'is_in_stock', 'low_stock_threshold')
        }),
        ('Изображения', {
            'fields': ('main_image',)
        }),
        ('Характеристики', {
            'fields': ('is_organic', 'harvest_date', 'variety')
        }),
        ('Статус', {
            'fields': ('is_active', 'is_featured', 'is_new')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('Статистика', {
            'fields': ('views_count', 'sales_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'is_verified_purchase', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_verified_purchase', 'is_approved', 'created_at']
    search_fields = ['product__name', 'user__username', 'title', 'comment']
    readonly_fields = ['created_at', 'updated_at']

