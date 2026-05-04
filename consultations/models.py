from django.db import models
from django.conf import settings
from django.utils import timezone
from cloudinary.models import CloudinaryField


class Expert(models.Model):
    """Expert/Counselor model for consultations"""
    
    EXPERTISE_CHOICES = [
        ('beginner', 'Beginner Trading'),
        ('technical', 'Technical Analysis'),
        ('fundamental', 'Fundamental Analysis'),
        ('defi', 'DeFi & Web3'),
        ('tax', 'Tax & Compliance'),
        ('risk', 'Risk Management'),
        ('portfolio', 'Portfolio Management'),
        ('trading_psychology', 'Trading Psychology'),
    ]
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='expert_profile',
        null=True,
        blank=True
    )
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=200, help_text="e.g., Senior Crypto Analyst")
    bio = models.TextField()
    expertise = models.CharField(max_length=50, choices=EXPERTISE_CHOICES)
    years_experience = models.IntegerField(default=0)
    profile_picture = CloudinaryField('profile_picture', folder='experts/', blank=True, null=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=45)
    is_available = models.BooleanField(default=True)
    languages = models.CharField(max_length=100, default="English", help_text="Comma-separated languages")
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.0)
    total_consultations = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.get_expertise_display()}"
    
    def update_rating(self):
        """Update expert rating based on reviews"""
        from .models import ConsultationReview
        reviews = ConsultationReview.objects.filter(consultation__expert=self, is_published=True)
        if reviews.exists():
            avg_rating = reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.rating = round(avg_rating, 2)
            self.save()


class ConsultationBooking(models.Model):
    TYPE_CHOICES = [('30min', '30 Minutes'), ('60min', '60 Minutes')]
    STATUS_CHOICES = [
        ('pending', 'Pending Payment'),
        ('pending_confirmation', 'Pending Confirmation'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('rescheduled', 'Rescheduled'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='consultation_bookings')
    expert = models.ForeignKey(Expert, on_delete=models.CASCADE, related_name='consultations', null=True)
    consultation_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    duration = models.IntegerField(default=30)
    topic = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    zoom_link = models.URLField(blank=True, null=True)
    meeting_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_applied = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_reference = models.CharField(max_length=100, blank=True, null=True)
    cancellation_reason = models.TextField(blank=True, null=True)
    rescheduled_from = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-scheduled_date', '-scheduled_time']
    
    def __str__(self):
        expert_name = self.expert.name if self.expert else "Unassigned"
        return f"{self.user.email} - {expert_name} - {self.scheduled_date}"
    
    def is_upcoming(self):
        booking_datetime = timezone.make_aware(
            timezone.datetime.combine(self.scheduled_date, self.scheduled_time)
        )
        return booking_datetime > timezone.now() and self.status == 'confirmed'


class ConsultationReview(models.Model):
    """Review for completed consultations"""
    
    consultation = models.OneToOneField(ConsultationBooking, on_delete=models.CASCADE, related_name='review')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Review for {self.consultation} - {self.rating} stars"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.consultation.expert:
            self.consultation.expert.update_rating()


class AvailableTimeSlot(models.Model):
    """Available time slots for experts"""
    
    expert = models.ForeignKey(Expert, on_delete=models.CASCADE, related_name='available_slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['date', 'start_time']
        unique_together = ['expert', 'date', 'start_time']
    
    def __str__(self):
        return f"{self.expert.name} - {self.date} {self.start_time}-{self.end_time}"