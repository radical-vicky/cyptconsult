from django.contrib import admin
from .models import TradeSignal
from cloudinary.utils import cloudinary_url


class TradeSignalAdmin(admin.ModelAdmin):
    list_display = ('coin_pair', 'signal_type', 'entry_price', 'status', 'risk_level', 'created_at')
    list_filter = ('signal_type', 'status', 'risk_level')
    search_fields = ('coin_pair', 'rationale')
    readonly_fields = ('created_at', 'updated_at', 'cloudinary_image_preview', 'cloudinary_video_preview')
    
    fieldsets = (
        ('Signal Details', {
            'fields': ('coin_pair', 'signal_type', 'entry_price', 'tp1', 'tp2', 'tp3', 'stop_loss')
        }),
        ('Additional Info', {
            'fields': ('rationale', 'risk_level', 'leverage', 'status', 'created_by')
        }),
        ('Chart Media (Cloudinary)', {
            'fields': ('chart_image', 'chart_video', 'chart_url', 'cloudinary_image_preview', 'cloudinary_video_preview'),
            'classes': ('wide',),
            'description': 'Upload chart images or videos using Cloudinary'
        }),
        ('Performance', {
            'fields': ('actual_exit_price', 'profit_percentage'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'published_at'),
            'classes': ('collapse',)
        }),
    )
    
    def cloudinary_image_preview(self, obj):
        if obj.chart_image:
            try:
                # Get the image URL from Cloudinary
                if hasattr(obj.chart_image, 'url'):
                    url = obj.chart_image.url
                elif hasattr(obj.chart_image, 'public_id'):
                    url, options = cloudinary_url(obj.chart_image.public_id, width=200, height=150, crop='fill')
                else:
                    url = str(obj.chart_image)
                return f'<img src="{url}" style="max-width: 200px; max-height: 150px; border-radius: 8px;" />'
            except Exception as e:
                return f"Error loading image: {str(e)}"
        return "No image uploaded"
    cloudinary_image_preview.allow_tags = True
    cloudinary_image_preview.short_description = 'Image Preview'
    
    def cloudinary_video_preview(self, obj):
        if obj.chart_video:
            try:
                if hasattr(obj.chart_video, 'url'):
                    url = obj.chart_video.url
                elif hasattr(obj.chart_video, 'public_id'):
                    url, options = cloudinary_url(obj.chart_video.public_id, resource_type='video', width=200, height=150, crop='fill')
                else:
                    url = str(obj.chart_video)
                return f'<video width="200" height="150" controls style="border-radius: 8px;"><source src="{url}" type="video/mp4"></video>'
            except Exception as e:
                return f"Error loading video: {str(e)}"
        return "No video uploaded"
    cloudinary_video_preview.allow_tags = True
    cloudinary_video_preview.short_description = 'Video Preview'


# Register the model
admin.site.register(TradeSignal, TradeSignalAdmin)