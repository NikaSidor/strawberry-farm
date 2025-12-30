"""
Views for SEO app
"""
from django.http import HttpResponse
from django.template import loader
from django.urls import reverse
from django.conf import settings
from apps.products.models import Product
from apps.blog.models import BlogPost


def sitemap_view(request):
    """Generate XML sitemap"""
    template = loader.get_template('seo/sitemap.xml')
    
    # Static pages
    static_pages = [
        {'url': '/', 'priority': 1.0, 'changefreq': 'daily'},
        {'url': '/products/', 'priority': 0.9, 'changefreq': 'daily'},
        {'url': '/subscriptions/', 'priority': 0.8, 'changefreq': 'weekly'},
        {'url': '/tours/', 'priority': 0.8, 'changefreq': 'weekly'},
        {'url': '/blog/', 'priority': 0.7, 'changefreq': 'daily'},
    ]
    
    # Products
    products = Product.objects.filter(is_active=True)
    product_pages = [
        {
            'url': f'/products/{product.slug}/',
            'priority': 0.8,
            'changefreq': 'weekly',
            'lastmod': product.updated_at
        }
        for product in products
    ]
    
    # Blog posts
    posts = BlogPost.objects.filter(status='published')
    blog_pages = [
        {
            'url': f'/blog/{post.slug}/',
            'priority': 0.6,
            'changefreq': 'monthly',
            'lastmod': post.updated_at
        }
        for post in posts
    ]
    
    context = {
        'domain': settings.SITE_DOMAIN,
        'pages': static_pages + product_pages + blog_pages
    }
    
    return HttpResponse(
        template.render(context, request),
        content_type='application/xml'
    )


def robots_txt_view(request):
    """Generate robots.txt"""
    lines = [
        "User-Agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /api/",
        f"Sitemap: https://{settings.SITE_DOMAIN}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")

