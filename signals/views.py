# signals/views.py
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.utils import timezone
from .models import TradeSignal
from accounts.models import UserSubscription


def signal_list(request):
    """Display list of trading signals - only for subscribed users"""
    context = {}
    
    if request.user.is_authenticated:
        # Check if user has active subscription
        has_active_subscription = UserSubscription.objects.filter(
            user=request.user,
            status='active',
            end_date__gt=timezone.now()
        ).exists()
        
        context['has_active_subscription'] = has_active_subscription
        
        # Only show signals if user has active subscription
        if has_active_subscription:
            signals = TradeSignal.objects.filter(status__in=['ACTIVE', 'PENDING']).order_by('-created_at')
            
            paginator = Paginator(signals, 12)
            page_number = request.GET.get('page')
            page_obj = paginator.get_page(page_number)
            
            context['signals'] = page_obj
    else:
        context['has_active_subscription'] = False
    
    return render(request, 'signals/list.html', context)


def signal_detail(request, pk):
    """Display single signal detail"""
    signal = get_object_or_404(TradeSignal, pk=pk)
    
    context = {
        'signal': signal,
    }
    return render(request, 'signals/detail.html', context)


# signals/views.py
def signal_history(request):
    """Display signal history"""
    signals = TradeSignal.objects.all().order_by('-created_at')
    
    paginator = Paginator(signals, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'signals': page_obj,
        'is_history': True,
    }
    return render(request, 'signals/history.html', context)