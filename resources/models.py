from django.db import models
from django.conf import settings
from cloudinary.models import CloudinaryField
from django.utils import timezone


class EducationalContent(models.Model):
    CONTENT_TYPES = [('article', 'Article'), ('video', 'Video'), ('guide', 'Guide')]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    description = models.TextField()
    content = models.TextField()
    video_url = models.URLField(blank=True, null=True)
    thumbnail = CloudinaryField('thumbnail', folder='resources/', blank=True, null=True)
    category = models.CharField(max_length=100)
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    is_free = models.BooleanField(default=True)
    requires_subscription = models.CharField(max_length=20, blank=True, null=True)
    views = models.IntegerField(default=0)
    likes = models.IntegerField(default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def increment_views(self):
        self.views += 1
        self.save()
    
    def get_thumbnail_url(self):
        """Helper method to get thumbnail URL safely"""
        if self.thumbnail:
            try:
                return self.thumbnail.url
            except:
                return None
        return None
    
    def get_short_description(self):
        """Get truncated description"""
        return self.description[:100] + '...' if len(self.description) > 100 else self.description