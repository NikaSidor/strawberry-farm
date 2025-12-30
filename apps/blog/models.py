"""
Модели блога
"""
from django.db import models
from ckeditor_uploader.fields import RichTextUploadingField
from taggit.managers import TaggableManager


class BlogCategory(models.Model):
    """Категории блога"""
    name = models.CharField(max_length=100, verbose_name='Название')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='URL')
    description = models.TextField(blank=True, verbose_name='Описание')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    class Meta:
        verbose_name = 'Категория блога'
        verbose_name_plural = 'Категории блога'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class BlogPost(models.Model):
    """Статьи блога"""
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('published', 'Опубликовано'),
        ('archived', 'В архиве'),
    ]
    
    title = models.CharField(max_length=300, verbose_name='Заголовок')
    slug = models.SlugField(max_length=300, unique=True, verbose_name='URL')
    
    category = models.ForeignKey(
        BlogCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='posts',
        verbose_name='Категория'
    )
    
    author = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='blog_posts',
        verbose_name='Автор'
    )
    
    # Content
    excerpt = models.TextField(
        max_length=500,
        verbose_name='Краткое описание'
    )
    content = RichTextUploadingField(verbose_name='Содержание')
    
    # Featured image
    featured_image = models.ImageField(
        upload_to='blog/',
        verbose_name='Главное изображение'
    )
    featured_image_alt = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Alt текст изображения'
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name='Статус'
    )
    
    # Publishing
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата публикации'
    )
    
    # Tags
    tags = TaggableManager(verbose_name='Теги', blank=True)
    
    # SEO
    meta_title = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='SEO заголовок'
    )
    meta_description = models.TextField(
        blank=True,
        verbose_name='SEO описание'
    )
    
    # Stats
    views_count = models.IntegerField(default=0, verbose_name='Просмотры')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Статья блога'
        verbose_name_plural = 'Статьи блога'
        ordering = ['-published_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['status', 'published_at']),
        ]
    
    def __str__(self):
        return self.title


class BlogImage(models.Model):
    """Дополнительные изображения для статей"""
    post = models.ForeignKey(
        BlogPost,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Статья'
    )
    image = models.ImageField(upload_to='blog/gallery/', verbose_name='Изображение')
    caption = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Подпись'
    )
    alt_text = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Alt текст'
    )
    
    # EXIF data for photos from Canon 550D
    camera_model = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Модель камеры'
    )
    focal_length = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Фокусное расстояние'
    )
    aperture = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Диафрагма'
    )
    iso = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='ISO'
    )
    shutter_speed = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Выдержка'
    )
    
    order = models.IntegerField(default=0, verbose_name='Порядок')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата загрузки')
    
    class Meta:
        verbose_name = 'Изображение блога'
        verbose_name_plural = 'Изображения блога'
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.post.title} - Изображение {self.order}"


class BlogVideo(models.Model):
    """Видео для статей"""
    post = models.ForeignKey(
        BlogPost,
        on_delete=models.CASCADE,
        related_name='videos',
        verbose_name='Статья'
    )
    
    title = models.CharField(max_length=200, verbose_name='Название')
    
    # Video can be uploaded or linked (YouTube, Vimeo)
    video_file = models.FileField(
        upload_to='blog/videos/',
        blank=True,
        null=True,
        verbose_name='Видео файл'
    )
    youtube_url = models.URLField(
        blank=True,
        verbose_name='YouTube URL'
    )
    vimeo_url = models.URLField(
        blank=True,
        verbose_name='Vimeo URL'
    )
    
    thumbnail = models.ImageField(
        upload_to='blog/video_thumbnails/',
        blank=True,
        null=True,
        verbose_name='Превью'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )
    
    duration = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Длительность (секунды)'
    )
    
    order = models.IntegerField(default=0, verbose_name='Порядок')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата загрузки')
    
    class Meta:
        verbose_name = 'Видео блога'
        verbose_name_plural = 'Видео блога'
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.post.title} - {self.title}"


class Recipe(models.Model):
    """Рецепты с клубникой"""
    DIFFICULTY_CHOICES = [
        ('easy', 'Легкий'),
        ('medium', 'Средний'),
        ('hard', 'Сложный'),
    ]
    
    post = models.OneToOneField(
        BlogPost,
        on_delete=models.CASCADE,
        related_name='recipe',
        verbose_name='Статья'
    )
    
    # Recipe specifics
    prep_time = models.IntegerField(
        verbose_name='Время подготовки (минуты)'
    )
    cook_time = models.IntegerField(
        verbose_name='Время приготовления (минуты)'
    )
    servings = models.IntegerField(verbose_name='Порций')
    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
        verbose_name='Сложность'
    )
    
    ingredients = models.TextField(verbose_name='Ингредиенты')
    instructions = models.TextField(verbose_name='Инструкции')
    
    # Nutrition (optional)
    calories = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Калории'
    )
    
    class Meta:
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
    
    def __str__(self):
        return self.post.title
    
    def get_total_time(self):
        """Общее время приготовления"""
        return self.prep_time + self.cook_time

