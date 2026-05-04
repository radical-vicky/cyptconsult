from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from .models import Expert, ConsultationBooking, ConsultationReview, AvailableTimeSlot


class ExpertAdmin(admin.ModelAdmin):
    list_display = ('name', 'title', 'expertise', 'hourly_rate', 'is_available', 'rating', 'total_consultations', 'profile_preview')
    list_filter = ('expertise', 'is_available', 'languages')
    search_fields = ('name', 'title', 'bio', 'expertise')
    readonly_fields = ('rating', 'total_consultations', 'created_at', 'profile_preview_large')
    
    fieldsets = (
        ('Personal Info', {
            'fields': ('user', 'name', 'title', 'bio', 'profile_picture', 'languages')
        }),
        ('Professional Info', {
            'fields': ('expertise', 'years_experience', 'hourly_rate', 'is_available')
        }),
        ('Statistics', {
            'fields': ('rating', 'total_consultations', 'created_at')
        }),
    )
    
    def profile_preview(self, obj):
        if obj.profile_picture:
            return format_html('<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover;" />', obj.profile_picture.url)
        return "No image"
    profile_preview.short_description = 'Photo'
    
    def profile_preview_large(self, obj):
        if obj.profile_picture:
            return format_html('<img src="{}" style="max-width: 150px; border-radius: 10px;" />', obj.profile_picture.url)
        return "No image uploaded"
    profile_preview_large.short_description = 'Profile Picture Preview'
    
    actions = ['make_available', 'make_unavailable']
    
    def make_available(self, request, queryset):
        updated = queryset.update(is_available=True)
        self.message_user(request, f'{updated} experts marked as available.')
    make_available.short_description = "Mark selected experts as available"
    
    def make_unavailable(self, request, queryset):
        updated = queryset.update(is_available=False)
        self.message_user(request, f'{updated} experts marked as unavailable.')
    make_unavailable.short_description = "Mark selected experts as unavailable"


class ConsultationBookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_email', 'expert_name', 'consultation_type', 'scheduled_datetime', 'status', 'payment_status_display', 'final_price')
    list_filter = ('status', 'consultation_type', 'scheduled_date', 'expert')
    search_fields = ('user__email', 'user__full_name', 'expert__name', 'topic')
    readonly_fields = ('created_at', 'updated_at', 'payment_reference', 'zoom_link_preview')
    
    fieldsets = (
        ('Client Information', {
            'fields': ('user', 'topic', 'description')
        }),
        ('Expert Information', {
            'fields': ('expert', 'consultation_type', 'duration')
        }),
        ('Schedule', {
            'fields': ('scheduled_date', 'scheduled_time', 'zoom_link', 'meeting_id', 'zoom_link_preview')
        }),
        ('Payment', {
            'fields': ('price', 'discount_applied', 'final_price', 'payment_reference')
        }),
        ('Status', {
            'fields': ('status', 'cancellation_reason', 'rescheduled_from')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User'
    user_email.admin_order_field = 'user__email'
    
    def expert_name(self, obj):
        if obj.expert:
            return obj.expert.name
        return "Unassigned"
    expert_name.short_description = 'Expert'
    expert_name.admin_order_field = 'expert__name'
    
    def scheduled_datetime(self, obj):
        return f"{obj.scheduled_date} at {obj.scheduled_time}"
    scheduled_datetime.short_description = 'Date & Time'
    
    def payment_status_display(self, obj):
        """Display payment status with color coding"""
        if obj.payment_reference:
            return format_html('<span style="color: #27ae60; font-weight: bold;">{} Paid</span>', '✓')
        return format_html('<span style="color: #e74c3c; font-weight: bold;">{} Pending</span>', '●')
    payment_status_display.short_description = 'Payment Status'
    
    def zoom_link_preview(self, obj):
        if obj.zoom_link:
            return format_html('<a href="{}" target="_blank" style="color: #3498db;">Join Meeting</a>', obj.zoom_link)
        return "No link generated"
    zoom_link_preview.short_description = 'Zoom Link'
    
    actions = ['confirm_bookings', 'cancel_bookings', 'mark_as_completed']
    
    def confirm_bookings(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'{updated} bookings confirmed.')
    confirm_bookings.short_description = "Confirm selected bookings"
    
    def cancel_bookings(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'{updated} bookings cancelled.')
    cancel_bookings.short_description = "Cancel selected bookings"
    
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'{updated} bookings marked as completed.')
    mark_as_completed.short_description = "Mark as completed"


class ConsultationReviewAdmin(admin.ModelAdmin):
    list_display = ('consultation', 'user', 'rating', 'comment_preview', 'created_at')
    list_filter = ('rating', 'is_published')
    search_fields = ('user__email', 'comment')
    readonly_fields = ('created_at',)
    
    def comment_preview(self, obj):
        return obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
    comment_preview.short_description = 'Comment'


class AvailableTimeSlotAdmin(admin.ModelAdmin):
    list_display = ('expert', 'date', 'start_time', 'end_time', 'is_booked')
    list_filter = ('is_booked', 'date', 'expert')
    search_fields = ('expert__name',)
    
    actions = ['mark_as_booked', 'mark_as_available']
    
    def mark_as_booked(self, request, queryset):
        updated = queryset.update(is_booked=True)
        self.message_user(request, f'{updated} slots marked as booked.')
    mark_as_booked.short_description = "Mark as booked"
    
    def mark_as_available(self, request, queryset):
        updated = queryset.update(is_booked=False)
        self.message_user(request, f'{updated} slots marked as available.')
    mark_as_available.short_description = "Mark as available"


# Register all models
admin.site.register(Expert, ExpertAdmin)
admin.site.register(ConsultationBooking, ConsultationBookingAdmin)
admin.site.register(ConsultationReview, ConsultationReviewAdmin)
admin.site.register(AvailableTimeSlot, AvailableTimeSlotAdmin)

# Custom admin site header
admin.site.site_header = "CryptoConsult Admin - Consultation Management"
admin.site.site_title = "CryptoConsult Admin Portal"
admin.site.index_title = "Welcome to CryptoConsult Admin Dashboard"