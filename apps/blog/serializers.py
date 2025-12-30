"""
Serializers for blog app
"""
from rest_framework import serializers
from .models import BlogCategory, BlogPost, BlogImage, BlogVideo, Recipe


class BlogCategorySerializer(serializers.ModelSerializer):
    posts_count = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogCategory
        fields = ['id', 'name', 'slug', 'description', 'posts_count']
    
    def get_posts_count(self, obj):
        return obj.posts.filter(status='published').count()


class BlogImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogImage
        fields = [
            'id', 'image', 'caption', 'alt_text',
            'camera_model', 'focal_length', 'aperture',
            'iso', 'shutter_speed', 'order'
        ]


class BlogVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogVideo
        fields = [
            'id', 'title', 'video_file', 'youtube_url',
            'vimeo_url', 'thumbnail', 'description',
            'duration', 'order'
        ]


class RecipeSerializer(serializers.ModelSerializer):
    total_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Recipe
        fields = [
            'prep_time', 'cook_time', 'total_time',
            'servings', 'difficulty', 'ingredients',
            'instructions', 'calories'
        ]
    
    def get_total_time(self, obj):
        return obj.get_total_time()


class BlogPostListSerializer(serializers.ModelSerializer):
    """Упрощенный serializer для списка статей"""
    category = BlogCategorySerializer(read_only=True)
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    tags_list = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'category', 'author_name',
            'excerpt', 'featured_image', 'featured_image_alt',
            'published_at', 'views_count', 'tags_list'
        ]
    
    def get_tags_list(self, obj):
        return [tag.name for tag in obj.tags.all()]


class BlogPostDetailSerializer(serializers.ModelSerializer):
    """Детальный serializer для отдельной статьи"""
    category = BlogCategorySerializer(read_only=True)
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    images = BlogImageSerializer(many=True, read_only=True)
    videos = BlogVideoSerializer(many=True, read_only=True)
    recipe = RecipeSerializer(read_only=True)
    tags_list = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'category', 'author_name',
            'excerpt', 'content', 'featured_image',
            'featured_image_alt', 'images', 'videos', 'recipe',
            'published_at', 'views_count', 'tags_list',
            'meta_title', 'meta_description'
        ]
    
    def get_tags_list(self, obj):
        return [tag.name for tag in obj.tags.all()]

