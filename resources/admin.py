from django.contrib import admin
from django.utils.html import format_html
from .models import EducationalContent


class EducationalContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'content_type', 'category', 'is_published', 'views', 'thumbnail_preview', 'created_at')
    list_filter = ('content_type', 'category', 'is_published', 'is_free')
    search_fields = ('title', 'description', 'content', 'tags')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views', 'likes', 'created_at', 'updated_at', 'thumbnail_preview_large')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'content_type', 'category', 'tags')
        }),
        ('Content', {
            'fields': ('description', 'content', 'video_url')
        }),
        ('Media', {
            'fields': ('thumbnail', 'thumbnail_preview_large'),
            'classes': ('wide',),
        }),
        ('Settings', {
            'fields': ('is_free', 'requires_subscription', 'is_published', 'created_by')
        }),
        ('Statistics', {
            'fields': ('views', 'likes', 'created_at', 'updated_at', 'published_at'),
            'classes': ('collapse',),
        }),
    )
    
    def thumbnail_preview(self, obj):
        """Show small thumbnail preview in list view"""
        if obj.thumbnail:
            try:
                return format_html(
                    '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 8px;" />',
                    obj.thumbnail.url
                )
            except:
                return "No image"
        return "No image"
    thumbnail_preview.short_description = 'Thumbnail'
    
    def thumbnail_preview_large(self, obj):
        """Show larger thumbnail preview in detail view"""
        if obj.thumbnail:
            try:
                return format_html(
                    '<div style="margin-top: 10px;">'
                    '<img src="{}" style="max-width: 300px; max-height: 200px; object-fit: cover; border-radius: 8px; border: 1px solid #ddd;" />'
                    '<p style="margin-top: 5px; color: #666; font-size: 12px;">Thumbnail preview</p>'
                    '</div>',
                    obj.thumbnail.url
                )
            except:
                return "Error loading image"
        return "No image uploaded"
    thumbnail_preview_large.short_description = 'Thumbnail Preview'
    
    def save_model(self, request, obj, form, change):
        """Auto-set created_by and published_at on save"""
        if not obj.pk:
            obj.created_by = request.user
        if obj.is_published and not obj.published_at:
            obj.published_at = timezone.now()
        super().save_model(request, obj, form, change)
    
    actions = ['publish_selected', 'unpublish_selected']
    
    def publish_selected(self, request, queryset):
        """Bulk publish selected resources"""
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} resources were successfully published.')
    publish_selected.short_description = "Publish selected resources"
    
    def unpublish_selected(self, request, queryset):
        """Bulk unpublish selected resources"""
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} resources were successfully unpublished.')
    unpublish_selected.short_description = "Unpublish selected resources"


# Register the model
admin.site.register(EducationalContent, EducationalContentAdmin)