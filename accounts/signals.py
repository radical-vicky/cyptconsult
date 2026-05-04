from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import CustomUser, UserSubscription, Referral
import uuid

@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    """Create additional user data when new user registers"""
    if created:
        # Generate unique referral code
        if not instance.referral_code:
            instance.referral_code = str(uuid.uuid4())[:8].upper()
            instance.save()
        
        # Send welcome email
        try:
            subject = 'Welcome to CryptoConsult! 🚀'
            message = f"""
            Hi {instance.full_name},
            
            Welcome to CryptoConsult! We're excited to have you on board.
            
            Here's what you can do next:
            ✅ Complete your profile
            ✅ Explore our subscription plans
            ✅ Check out our educational resources
            ✅ Book a consultation with our experts
            
            Your referral code: {instance.referral_code}
            Share it with friends and earn rewards!
            
            Start your trading journey today!
            
            Best regards,
            CryptoConsult Team
            """
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [instance.email],
                fail_silently=True,
            )
        except Exception as e:
            print(f"Welcome email failed: {e}")

@receiver(post_save, sender=UserSubscription)
def activate_subscription(sender, instance, created, **kwargs):
    """Activate subscription when payment is completed"""
    if instance.status == 'active' and not instance.user.is_active_subscriber:
        user = instance.user
        user.is_active_subscriber = True
        user.subscription_plan = instance.plan.name.lower()
        user.subscription_start = instance.start_date
        user.subscription_end = instance.end_date
        user.save()

@receiver(post_save, sender=Referral)
def process_referral_completion(sender, instance, created, **kwargs):
    """Process referral rewards when a referred user makes first payment"""
    if instance.status == 'completed' and not instance.reward_paid:
        # Add reward to referrer's account
        referrer = instance.referrer
        referrer.referral_earnings += instance.reward_amount
        referrer.save()
        
        instance.reward_paid = True
        instance.save()
        
        # Send notification to referrer
        try:
            send_mail(
                'You earned a referral reward! 🎉',
                f'Congratulations! Your referral {instance.referred.email} has made their first purchase.\n\nYou earned ${instance.reward_amount} in referral rewards!\n\nKeep sharing your referral code: {referrer.referral_code}',
                settings.DEFAULT_FROM_EMAIL,
                [referrer.email],
                fail_silently=True
            )
        except:
            pass

# Note: PaymentTransaction signal handlers should be in payments/signals.py