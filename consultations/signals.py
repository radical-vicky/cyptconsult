from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import ConsultationBooking

@receiver(post_save, sender=ConsultationBooking)
def send_booking_confirmation(sender, instance, created, **kwargs):
    """Send booking confirmation email"""
    if created and instance.status == 'confirmed':
        try:
            subject = 'Consultation Booking Confirmed - CryptoConsult'
            message = f"""
            Hi {instance.user.full_name},
            
            Your consultation has been confirmed!
            
            Details:
            Date: {instance.scheduled_date}
            Time: {instance.scheduled_time}
            Duration: {instance.consultation_type}
            Topic: {instance.topic}
            
            Zoom Link: {instance.zoom_link}
            
            Add to your calendar and join at the scheduled time.
            
            Best regards,
            CryptoConsult Team
            """
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [instance.user.email],
                fail_silently=True
            )
        except:
            pass