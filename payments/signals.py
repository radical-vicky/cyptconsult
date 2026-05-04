from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import PaymentTransaction
from accounts.models import UserSubscription, ConsultationBooking

@receiver(post_save, sender=PaymentTransaction)
def process_payment_completion(sender, instance, created, **kwargs):
    """Handle payment completion"""
    if instance.status == 'completed' and not created:
        if instance.payment_type == 'subscription':
            # Activate the associated subscription
            try:
                subscription = UserSubscription.objects.get(payment_reference=instance.reference_id)
                subscription.status = 'active'
                subscription.save()
            except UserSubscription.DoesNotExist:
                pass
        
        elif instance.payment_type == 'consultation':
            # Confirm the consultation booking
            try:
                booking = ConsultationBooking.objects.get(id=instance.reference_id)
                booking.status = 'confirmed'
                booking.save()
            except ConsultationBooking.DoesNotExist:
                pass