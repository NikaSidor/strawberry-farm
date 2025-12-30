"""
Admin configuration for blog app
"""
from django.contrib import admin
from .models import BlogCategory, BlogPost, BlogImage, BlogVideo, Recipe


class BlogImageInline(admin.TabularInline):
    model = BlogImage
    extra = 1


class BlogVideoInline(admin.TabularInline):
    model = BlogVideo
    extra = 1


class RecipeInline(admin.StackedInline):
    model = Recipe
    extra = 0


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'category', 'author', 'status',
        'published_at', 'views_count', 'created_at'
    ]
    list_filter = ['status', 'category', 'published_at', 'created_at']
    search_fields = ['title', 'content', 'excerpt']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['views_count', 'created_at', 'updated_at']
    inlines = [BlogImageInline, BlogVideoInline, RecipeInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'category', 'author')
        }),
        ('Содержание', {
            'fields': ('excerpt', 'content', 'featured_image', 'featured_image_alt')
        }),
        ('Публикация', {
            'fields': ('status', 'published_at')
        }),
        ('Теги', {
            'fields': ('tags',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Статистика', {
            'fields': ('views_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = [
        'post', 'difficulty', 'prep_time',
        'cook_time', 'servings', 'calories'
    ]
    list_filter = ['difficulty']
    search_fields = ['post__title', 'ingredients', 'instructions']

