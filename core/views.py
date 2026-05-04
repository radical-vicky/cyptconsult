from django.shortcuts import render
from django.utils import timezone
from accounts.models import SubscriptionPlan, UserSubscription
from signals.models import TradeSignal
from accounts.models import CustomUser


def home(request):
    # Get statistics from database
    total_users = CustomUser.objects.count()
    
    # Calculate win rate from successful trades
    total_signals = TradeSignal.objects.count()
    if total_signals > 0:
        successful_signals = TradeSignal.objects.filter(status='hit_tp1').count()
        win_rate = round((successful_signals / total_signals) * 100)
    else:
        win_rate = 0
    
    # Get recent signals
    recent_signals = TradeSignal.objects.filter(status='active').order_by('-created_at')[:5]
    
    # Success rate (percentage of profitable trades)
    success_rate = win_rate
    
    context = {
        'total_users': total_users,
        'win_rate': win_rate,
        'total_signals': total_signals,
        'success_rate': success_rate,
        'recent_signals': recent_signals,
    }
    
    return render(request, 'home.html', context)


def plans(request):
    plans = SubscriptionPlan.objects.filter(is_active=True).order_by('price_usd')
    
    # Get user's current active subscription if authenticated
    current_subscription = None
    if request.user.is_authenticated:
        current_subscription = UserSubscription.objects.filter(
            user=request.user,
            status='active',
            end_date__gt=timezone.now()
        ).first()
    
    # Mark popular plan and calculate yearly price
    for plan in plans:
        if plan.name.lower() == 'premium':
            plan.is_popular = True
        else:
            plan.is_popular = False
        
        # Calculate yearly price (20% discount)
        yearly_price = float(plan.price_usd) * 12 * 0.8
        plan.yearly_price = round(yearly_price, 2)
    
    context = {
        'plans': plans,
        'current_subscription': current_subscription,
    }
    return render(request, 'plans.html', context)


# core/views.py
from django.shortcuts import render
from allauth.socialaccount.providers.google.views import oauth2_login
from django.views.decorators.csrf import csrf_exempt

def custom_google_login(request):
    """Custom Google login view with loading page"""
    provider_url = request.build_absolute_uri('/accounts/google/login/callback/')
    
    # Get the original redirect URL
    next_url = request.GET.get('next', '')
    
    context = {
        'provider_url': f'/accounts/google/login/callback/?next={next_url}',
        'provider_name': 'Google',
    }
    
    return render(request, 'socialaccount/redirect.html', context)