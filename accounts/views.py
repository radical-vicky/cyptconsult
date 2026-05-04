from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.core.paginator import Paginator
from django.utils import timezone
from django.db.models import Sum, Count, Q
from django.http import JsonResponse, HttpResponse
from django.core.mail import send_mail
from django.conf import settings
from .models import (
    CustomUser, UserActivityLog, SubscriptionPlan, UserSubscription, 
    Referral, SupportTicket, TicketReply
)
from .forms import (
    UserProfileForm, CustomPasswordChangeForm, NotificationSettingsForm, SupportTicketForm
)
from allauth.account.views import LoginView, SignupView
from signals.models import TradeSignal
from consultations.models import ConsultationBooking
import json
from datetime import timedelta


class CustomLoginView(LoginView):
    template_name = 'account/login.html'


class CustomSignupView(SignupView):
    template_name = 'account/signup.html'


@login_required
def dashboard(request):
    user = request.user
    
    # Get all signals
    all_signals = TradeSignal.objects.all()
    total_signals = all_signals.count()
    
    # Count successful trades (hit any take profit level)
    successful_trades = TradeSignal.objects.filter(
        Q(status='hit_tp1') | Q(status='hit_tp2') | Q(status='hit_tp3')
    ).count()
    
    # Alternative: Count any signal that is not 'stopped_out' or 'expired'
    # successful_trades = TradeSignal.objects.exclude(
    #     status__in=['stopped_out', 'expired', 'pending']
    # ).count()
    
    # Calculate win rate
    if total_signals > 0:
        win_rate = (successful_trades / total_signals) * 100
    else:
        win_rate = 0
    
    # Get recent signals (last 10)
    recent_signals = TradeSignal.objects.filter(
        status='active'
    ).order_by('-created_at')[:10]
    
    # Get upcoming consultations
    upcoming_consultations = ConsultationBooking.objects.filter(
        user=user,
        scheduled_date__gte=timezone.now().date(),
        status='confirmed'
    ).order_by('scheduled_date', 'scheduled_time')[:5]
    
    # Get current subscription
    current_subscription = UserSubscription.objects.filter(
        user=user,
        status='active',
        end_date__gt=timezone.now()
    ).first()
    
    # Get subscription features
    subscription_features = user.get_subscription_features()
    
    # Get subscription status
    subscription_status = user.get_subscription_status()
    days_until_expiry = user.days_until_expiry()
    
    context = {
        'user': user,
        'total_signals': total_signals,
        'successful_trades': successful_trades,
        'win_rate': round(win_rate, 2),
        'subscription_status': subscription_status,
        'days_until_expiry': days_until_expiry,
        'recent_signals': recent_signals,
        'upcoming_consultations': upcoming_consultations,
        'current_subscription': current_subscription,
        'subscription_features': subscription_features,
        'consultation_discount': 20 if user.subscription_plan == 'premium' else 50 if user.subscription_plan == 'vip' else 0,
    }
    
    return render(request, 'account/dashboard.html', context)


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            UserActivityLog.objects.create(
                user=request.user,
                activity_type='profile_update',
                description='Updated profile information',
                ip_address=request.META.get('REMOTE_ADDR', ''),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
            )
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'account/profile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            UserActivityLog.objects.create(
                user=request.user,
                activity_type='password_change',
                description='Changed password',
                ip_address=request.META.get('REMOTE_ADDR', ''),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
            )
            messages.success(request, 'Your password has been changed successfully!')
            return redirect('accounts:profile')
    else:
        form = CustomPasswordChangeForm(request.user)
    
    return render(request, 'account/password_change.html', {'form': form})


@login_required
def security_settings(request):
    login_history = UserActivityLog.objects.filter(
        user=request.user,
        activity_type='login'
    )[:20]
    
    context = {
        'login_history': login_history,
        'two_factor_enabled': request.user.two_factor_enabled,
    }
    return render(request, 'account/security.html', context)


@login_required
def delete_account(request):
    if request.method == 'POST':
        user = request.user
        user.delete()
        messages.success(request, 'Your account has been deleted successfully.')
        return redirect('home')
    
    return render(request, 'account/delete_account.html')


@login_required
def notification_settings(request):
    if request.method == 'POST':
        form = NotificationSettingsForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notification settings updated!')
            return redirect('accounts:profile')
    else:
        form = NotificationSettingsForm(instance=request.user)
    
    return render(request, 'account/notification_settings.html', {'form': form})


@login_required
def support_tickets(request):
    tickets = SupportTicket.objects.filter(user=request.user).order_by('-created_at')
    
    if request.method == 'POST':
        form = SupportTicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
            messages.success(request, 'Support ticket created successfully!')
            return redirect('accounts:support_tickets')
    else:
        form = SupportTicketForm()
    
    return render(request, 'account/support_tickets.html', {'tickets': tickets, 'form': form})


@login_required
def support_ticket_detail(request, ticket_id):
    ticket = get_object_or_404(SupportTicket, id=ticket_id, user=request.user)
    
    if request.method == 'POST':
        message = request.POST.get('message')
        if message:
            reply = TicketReply.objects.create(
                ticket=ticket,
                user=request.user,
                message=message,
                is_staff_reply=False
            )
            messages.success(request, 'Reply added successfully!')
            return redirect('accounts:support_ticket_detail', ticket_id=ticket_id)
    
    return render(request, 'account/ticket_detail.html', {'ticket': ticket})


@login_required
def referral_program(request):
    referrals = Referral.objects.filter(referrer=request.user)
    
    stats = {
        'total_referrals': referrals.count(),
        'completed_referrals': referrals.filter(status='completed').count(),
        'total_earnings': referrals.aggregate(Sum('reward_amount'))['reward_amount__sum'] or 0,
    }
    
    referral_link = f"{getattr(settings, 'SITE_URL', 'http://localhost:8000')}/?ref={request.user.referral_code}"
    
    context = {
        'stats': stats,
        'referrals': referrals,
        'referral_link': referral_link,
        'referral_code': request.user.referral_code,
    }
    return render(request, 'account/referral.html', context)


@login_required
def activity_log(request):
    activities = UserActivityLog.objects.filter(user=request.user).order_by('-timestamp')
    paginator = Paginator(activities, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'account/activity_log.html', {'activities': page_obj})


def custom_403_view(request, exception=None):
    return render(request, '403.html', status=403)


def custom_404_view(request, exception=None):
    return render(request, '404.html', status=404)


def custom_500_view(request):
    return render(request, '500.html', status=500)