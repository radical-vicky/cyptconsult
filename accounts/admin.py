from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, EmailVerificationToken, PasswordResetToken, UserActivityLog,
    SubscriptionPlan, UserSubscription, SupportTicket, TicketReply, Referral
)


class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'full_name', 'phone_number', 'subscription_plan', 'is_active_subscriber', 'win_rate', 'date_joined')
    list_filter = ('subscription_plan', 'is_active_subscriber', 'is_active', 'is_staff', 'email_verified')
    search_fields = ('email', 'full_name', 'phone_number', 'telegram_id')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'phone_number', 'telegram_id', 'bio', 'profile_picture')}),
        ('Subscription', {'fields': ('subscription_plan', 'subscription_start', 'subscription_end', 'is_active_subscriber', 'auto_renew')}),
        ('Trading Stats', {'fields': ('total_signals_received', 'successful_trades', 'failed_trades', 'total_profit_loss', 'win_rate')}),
        ('Consultation Stats', {'fields': ('total_consultations', 'consultation_hours')}),
        ('Referral', {'fields': ('referral_code', 'referred_by', 'referral_earnings')}),
        ('Security', {'fields': ('two_factor_enabled', 'last_login_ip', 'is_banned', 'ban_reason')}),
        ('Notifications', {'fields': ('email_notifications', 'telegram_notifications', 'sms_notifications')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'phone_number', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ('win_rate', 'total_profit_loss', 'referral_earnings', 'created_at', 'updated_at')


class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_usd', 'price_kes', 'signals_per_day', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'start_date', 'end_date', 'status', 'is_active')
    list_filter = ('status', 'plan')
    search_fields = ('user__email', 'user__full_name')
    readonly_fields = ('created_at',)
    
    def is_active(self, obj):
        return obj.is_active()
    is_active.boolean = True
    is_active.short_description = 'Active'


class EmailVerificationTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'token', 'created_at', 'expires_at', 'is_valid')
    list_filter = ('created_at',)
    search_fields = ('user__email',)
    readonly_fields = ('token',)


class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'token', 'created_at', 'expires_at', 'used', 'is_valid')
    list_filter = ('used', 'created_at')
    search_fields = ('user__email',)


class UserActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'ip_address', 'timestamp')
    list_filter = ('activity_type',)
    search_fields = ('user__email', 'description')
    readonly_fields = ('timestamp',)


class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'priority', 'status', 'created_at')
    list_filter = ('status', 'priority')
    search_fields = ('user__email', 'subject', 'message')


class ReferralAdmin(admin.ModelAdmin):
    list_display = ('referrer', 'referred', 'status', 'reward_amount', 'created_at')
    list_filter = ('status',)
    search_fields = ('referrer__email', 'referred__email')


# Register all models
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(EmailVerificationToken, EmailVerificationTokenAdmin)
admin.site.register(PasswordResetToken, PasswordResetTokenAdmin)
admin.site.register(UserActivityLog, UserActivityLogAdmin)
admin.site.register(SubscriptionPlan, SubscriptionPlanAdmin)
admin.site.register(UserSubscription, UserSubscriptionAdmin)
admin.site.register(SupportTicket, SupportTicketAdmin)
admin.site.register(Referral, ReferralAdmin)

# Custom admin site header
admin.site.site_header = "CryptoConsult Administration"
admin.site.site_title = "CryptoConsult Admin Portal"
admin.site.index_title = "Welcome to CryptoConsult Admin Dashboard"