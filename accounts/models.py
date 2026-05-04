from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator
import uuid


class CustomUserManager(BaseUserManager):
    """Custom user manager for the CustomUser model without username field"""
    
    def create_user(self, email, full_name, phone_number=None, password=None, **extra_fields):
        """Create and save a regular user"""
        if not email:
            raise ValueError('The Email field must be set')
        if not full_name:
            raise ValueError('The Full Name field must be set')
        
        email = self.normalize_email(email)
        user = self.model(
            email=email,
            full_name=full_name,
            phone_number=phone_number,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, full_name, phone_number=None, password=None, **extra_fields):
        """Create and save a superuser"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, full_name, phone_number, password, **extra_fields)


class CustomUser(AbstractUser):
    """Extended user model for CryptoConsult"""
    
    # Remove username field - use email instead
    username = None
    
    # Basic Information
    email = models.EmailField(unique=True)
    phone_number = models.CharField(
        max_length=15, 
        blank=True, 
        null=True,
        validators=[
            RegexValidator(
                regex=r'^\+254[0-9]{9}$',
                message='Phone number must be in format +254XXXXXXXXX'
            )
        ]
    )
    telegram_id = models.CharField(max_length=50, blank=True, null=True)
    
    # Profile Information
    full_name = models.CharField(max_length=200)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    
    # Account Status
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    is_active_subscriber = models.BooleanField(default=False)
    is_banned = models.BooleanField(default=False)
    ban_reason = models.TextField(blank=True, null=True)
    
    # Subscription Information
    SUBSCRIPTION_CHOICES = [
        ('none', 'No Subscription'),
        ('basic', 'Basic'),
        ('premium', 'Premium'),
        ('vip', 'VIP'),
    ]
    subscription_plan = models.CharField(
        max_length=20,
        choices=SUBSCRIPTION_CHOICES,
        default='none'
    )
    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)
    auto_renew = models.BooleanField(default=False)
    
    # Trading Statistics
    total_signals_received = models.IntegerField(default=0)
    successful_trades = models.IntegerField(default=0)
    failed_trades = models.IntegerField(default=0)
    total_profit_loss = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    win_rate = models.FloatField(default=0.0)
    
    # Consultation Statistics
    total_consultations = models.IntegerField(default=0)
    consultation_hours = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Referral System
    referral_code = models.CharField(max_length=20, unique=True, blank=True, null=True)
    referred_by = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='referrals')
    referral_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Security
    two_factor_enabled = models.BooleanField(default=False)
    two_factor_secret = models.CharField(max_length=100, blank=True, null=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_login_device = models.TextField(blank=True, null=True)
    login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    
    # Notifications
    email_notifications = models.BooleanField(default=True)
    telegram_notifications = models.BooleanField(default=False)
    sms_notifications = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']
    
    objects = CustomUserManager()
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
    
    def __str__(self):
        return self.email
    
    def get_full_name(self):
        return self.full_name
    
    def get_short_name(self):
        return self.full_name.split()[0] if self.full_name else self.email
    
    def get_subscription_status(self):
        """Check if subscription is active"""
        if self.subscription_end and self.subscription_end > timezone.now():
            return 'active'
        elif self.subscription_end and self.subscription_end <= timezone.now():
            return 'expired'
        return 'inactive'
    
    def days_until_expiry(self):
        """Calculate days until subscription expires"""
        if self.subscription_end:
            delta = self.subscription_end - timezone.now()
            return max(0, delta.days)
        return 0
    
    def update_win_rate(self):
        """Update user's win rate percentage"""
        if self.total_signals_received > 0:
            self.win_rate = (self.successful_trades / self.total_signals_received) * 100
            self.save()
    
    def has_active_subscription(self):
        """Check if user has valid subscription"""
        return (self.is_active_subscriber and 
                self.subscription_end and 
                self.subscription_end > timezone.now())
    
    def get_subscription_features(self):
        """Get features for current subscription plan"""
        features = {
            'basic': {
                'signals_per_day': 3,
                'telegram_alerts': False,
                'consultation_discount': 0,
                'priority_support': False,
                'advanced_analytics': False,
                'api_access': False,
            },
            'premium': {
                'signals_per_day': 5,
                'telegram_alerts': True,
                'consultation_discount': 20,
                'priority_support': True,
                'advanced_analytics': False,
                'api_access': False,
            },
            'vip': {
                'signals_per_day': 8,
                'telegram_alerts': True,
                'consultation_discount': 50,
                'priority_support': True,
                'advanced_analytics': True,
                'api_access': True,
            },
            'none': {
                'signals_per_day': 0,
                'telegram_alerts': False,
                'consultation_discount': 0,
                'priority_support': False,
                'advanced_analytics': False,
                'api_access': False,
            }
        }
        return features.get(self.subscription_plan, features['none'])
    
    def can_receive_signals(self):
        """Check if user can receive signals based on subscription"""
        if not self.has_active_subscription():
            return False
        features = self.get_subscription_features()
        return features['signals_per_day'] > 0
    
    def is_locked(self):
        """Check if account is locked due to too many attempts"""
        if self.locked_until and self.locked_until > timezone.now():
            return True
        return False
    
    def increment_login_attempts(self):
        """Increment login attempts and lock if needed"""
        self.login_attempts += 1
        if self.login_attempts >= 5:
            self.locked_until = timezone.now() + timezone.timedelta(minutes=30)
        self.save()
    
    def reset_login_attempts(self):
        """Reset login attempts after successful login"""
        self.login_attempts = 0
        self.locked_until = None
        self.save()


class EmailVerificationToken(models.Model):
    """Model for email verification tokens"""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='email_tokens')
    token = models.UUIDField(default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    def is_valid(self):
        return timezone.now() < self.expires_at
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(days=1)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.user.email} - {self.token}"


class PasswordResetToken(models.Model):
    """Model for password reset tokens"""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='password_tokens')
    token = models.UUIDField(default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    
    def is_valid(self):
        return not self.used and timezone.now() < self.expires_at
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(hours=24)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.user.email} - {self.token}"


class UserActivityLog(models.Model):
    """Track user activities for security and analytics"""
    
    ACTIVITY_TYPES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('signup', 'Sign Up'),
        ('password_change', 'Password Change'),
        ('profile_update', 'Profile Update'),
        ('subscription_purchase', 'Subscription Purchase'),
        ('consultation_booked', 'Consultation Booked'),
        ('signal_received', 'Signal Received'),
        ('payment_made', 'Payment Made'),
        ('support_ticket', 'Support Ticket'),
        ('referral_used', 'Referral Used'),
        ('page_view', 'Page View'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPES)
    description = models.TextField()
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    location = models.CharField(max_length=200, blank=True, null=True)
    device_type = models.CharField(max_length=50, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['activity_type']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.activity_type} - {self.timestamp}"


class SubscriptionPlan(models.Model):
    """Model for subscription plans"""
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)
    price_usd = models.DecimalField(max_digits=10, decimal_places=2)
    price_kes = models.DecimalField(max_digits=10, decimal_places=2)
    signals_per_day = models.IntegerField()
    telegram_alerts = models.BooleanField(default=False)
    consultation_discount = models.IntegerField(default=0)
    priority_support = models.BooleanField(default=False)
    advanced_analytics = models.BooleanField(default=False)
    api_access = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    features = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['price_usd']
    
    def __str__(self):
        return f"{self.name} - ${self.price_usd}"


class UserSubscription(models.Model):
    """Model for tracking user subscriptions"""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    auto_renew = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
        ('pending', 'Pending'),
    ], default='pending')
    payment_reference = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def is_active(self):
        return self.status == 'active' and self.end_date > timezone.now()
    
    def days_remaining(self):
        if self.end_date > timezone.now():
            return (self.end_date - timezone.now()).days
        return 0
    
    def __str__(self):
        return f"{self.user.email} - {self.plan.name}"


class Referral(models.Model):
    """Model for referral tracking"""
    
    REFERRAL_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('expired', 'Expired'),
    ]
    
    referrer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_referrals')
    referred = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='received_referrals')
    referral_code = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=REFERRAL_STATUS, default='pending')
    reward_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reward_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['referrer', 'referred']
    
    def __str__(self):
        return f"{self.referrer.email} -> {self.referred.email}"


class SupportTicket(models.Model):
    """Model for customer support tickets"""
    
    TICKET_PRIORITY = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    TICKET_STATUS = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='tickets')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    priority = models.CharField(max_length=10, choices=TICKET_PRIORITY, default='medium')
    status = models.CharField(max_length=20, choices=TICKET_STATUS, default='open')
    attachment = models.FileField(upload_to='tickets/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.subject}"


class TicketReply(models.Model):
    """Model for replies to support tickets"""
    
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='replies')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    message = models.TextField()
    attachment = models.FileField(upload_to='ticket_replies/', blank=True, null=True)
    is_staff_reply = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Reply to {self.ticket.subject}"