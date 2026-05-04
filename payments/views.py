from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import PaymentTransaction
from .mpesa import MpesaClient
from accounts.models import UserSubscription, SubscriptionPlan
from consultations.models import ConsultationBooking
import uuid
import json
import logging
from datetime import timedelta

logger = logging.getLogger(__name__)
mpesa_client = MpesaClient()


@login_required
def checkout(request):
    """Generic checkout page"""
    context = {
        'stripe_key': getattr(settings, 'STRIPE_PUBLIC_KEY', ''),
        'mpesa_shortcode': getattr(settings, 'MPESA_SHORTCODE', '174379'),
    }
    return render(request, 'payments/checkout.html', context)


@login_required
def checkout_plan_direct(request, slug):
    """Direct checkout from plan"""
    plan = get_object_or_404(SubscriptionPlan, slug=slug, is_active=True)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        phone_number = request.POST.get('phone_number')
        
        if payment_method == 'mpesa':
            # Create pending transaction
            transaction = PaymentTransaction.objects.create(
                user=request.user,
                payment_type='subscription',
                payment_method='mpesa',
                amount=plan.price_usd,
                currency='USD',
                transaction_id=str(uuid.uuid4()),
                metadata={
                    'plan_slug': plan.slug,
                    'phone_number': phone_number,
                    'status': 'pending'
                },
                status='pending'
            )
            
            # Convert USD to KES
            amount_kes = int(float(plan.price_usd) * 130)
            
            # Initiate STK Push
            response = mpesa_client.stk_push(
                phone_number=phone_number,
                amount=amount_kes,
                account_reference=f"SUB-{plan.slug.upper()}",
                transaction_desc=f"{plan.name} Plan"
            )
            
            if response.get('ResponseCode') == '0':
                # Save checkout request ID
                transaction.metadata['checkout_request_id'] = response.get('CheckoutRequestID')
                transaction.metadata['merchant_request_id'] = response.get('MerchantRequestID')
                transaction.save()
                
                messages.info(request, 'STK Push sent to your phone. Please enter your PIN to complete payment.')
                return redirect('payments:payment_status', transaction_id=transaction.transaction_id)
            else:
                transaction.status = 'failed'
                transaction.save()
                error_msg = response.get('errorMessage', response.get('ResponseDescription', 'Unknown error'))
                messages.error(request, f'Payment initiation failed: {error_msg}')
                return redirect('payments:checkout_plan_direct', slug=slug)
        
        else:
            # Card payment simulation
            subscription = UserSubscription.objects.create(
                user=request.user,
                plan=plan,
                start_date=timezone.now(),
                end_date=timezone.now() + timedelta(days=30),
                status='active',
                payment_reference=str(uuid.uuid4())
            )
            
            PaymentTransaction.objects.create(
                user=request.user,
                payment_type='subscription',
                payment_method=payment_method,
                amount=plan.price_usd,
                currency='USD',
                transaction_id=str(uuid.uuid4()),
                reference_id=str(subscription.id),
                status='completed',
                completed_at=timezone.now()
            )
            
            user = request.user
            user.is_active_subscriber = True
            user.subscription_plan = plan.slug
            user.subscription_start = subscription.start_date
            user.subscription_end = subscription.end_date
            user.save()
            
            messages.success(request, f'Successfully subscribed to {plan.name}!')
            return redirect('payments:success')
    
    context = {'plan': plan}
    return render(request, 'payments/checkout.html', context)


@login_required
def checkout_consultation(request, booking_id):
    """Checkout for consultation booking"""
    booking = get_object_or_404(ConsultationBooking, id=booking_id, user=request.user)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        PaymentTransaction.objects.create(
            user=request.user,
            payment_type='consultation',
            payment_method=payment_method,
            amount=booking.final_price,
            currency='USD',
            transaction_id=str(uuid.uuid4()),
            reference_id=str(booking_id),
            status='completed',
            completed_at=timezone.now()
        )
        
        booking.status = 'confirmed'
        booking.save()
        
        messages.success(request, 'Consultation booked successfully!')
        return redirect('payments:success')
    
    context = {'consultation': booking}
    return render(request, 'payments/checkout.html', context)


@login_required
def payment_status(request, transaction_id):
    """Check payment status"""
    transaction = get_object_or_404(PaymentTransaction, transaction_id=transaction_id, user=request.user)
    
    if transaction.status == 'pending' and transaction.payment_method == 'mpesa':
        checkout_request_id = transaction.metadata.get('checkout_request_id')
        if checkout_request_id:
            result = mpesa_client.query_status(checkout_request_id)
            
            if result.get('ResultCode') == '0':
                transaction.status = 'completed'
                transaction.completed_at = timezone.now()
                transaction.save()
                
                plan_slug = transaction.metadata.get('plan_slug')
                if plan_slug:
                    plan = get_object_or_404(SubscriptionPlan, slug=plan_slug)
                    subscription = UserSubscription.objects.create(
                        user=request.user,
                        plan=plan,
                        start_date=timezone.now(),
                        end_date=timezone.now() + timedelta(days=30),
                        status='active',
                        payment_reference=transaction.transaction_id
                    )
                    
                    user = request.user
                    user.is_active_subscriber = True
                    user.subscription_plan = plan.slug
                    user.subscription_start = subscription.start_date
                    user.subscription_end = subscription.end_date
                    user.save()
                    
                    messages.success(request, 'Payment successful!')
                    return redirect('payments:success')
    
    return render(request, 'payments/payment_status.html', {'transaction': transaction})


@csrf_exempt
def mpesa_callback(request):
    """M-Pesa callback"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            logger.info(f"M-Pesa Callback received")
            return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Success'})
        except Exception as e:
            return JsonResponse({'ResultCode': 1, 'ResultDesc': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def payment_success(request):
    """Payment success page"""
    return render(request, 'payments/success.html')


def payment_cancelled(request):
    """Payment cancelled page"""
    return render(request, 'payments/cancelled.html')