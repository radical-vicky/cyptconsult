from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import ConsultationBooking, Expert
from .forms import ConsultationBookingForm


@login_required
def book_consultation(request):
    """Book a consultation with an expert"""
    if request.method == 'POST':
        expert_id = request.POST.get('expert_id')
        consultation_type = request.POST.get('consultation_type')
        scheduled_date = request.POST.get('scheduled_date')
        scheduled_time = request.POST.get('scheduled_time')
        topic = request.POST.get('topic')
        description = request.POST.get('description', '')
        
        expert = get_object_or_404(Expert, id=expert_id, is_available=True)
        
        # Calculate price based on expert's hourly rate
        if consultation_type == '30min':
            base_price = expert.hourly_rate / 2
            duration = 30
        else:
            base_price = expert.hourly_rate
            duration = 60
        
        # Apply discount based on user's subscription
        discount = 0
        if request.user.subscription_plan == 'premium':
            discount = 20
        elif request.user.subscription_plan == 'vip':
            discount = 50
        
        discount_applied = (base_price * discount) / 100
        final_price = base_price - discount_applied
        
        # Create booking
        booking = ConsultationBooking.objects.create(
            user=request.user,
            expert=expert,
            consultation_type=consultation_type,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            duration=duration,
            topic=topic,
            description=description,
            price=base_price,
            discount_applied=discount_applied,
            final_price=final_price,
            status='pending'
        )
        
        return redirect('payments:checkout_consultation', booking_id=booking.id)
    
    # Get all available experts
    experts = Expert.objects.filter(is_available=True)
    
    # Get user's discount for display
    discount = 0
    if request.user.subscription_plan == 'premium':
        discount = 20
    elif request.user.subscription_plan == 'vip':
        discount = 50
    
    context = {
        'experts': experts,
        'discount': discount,
    }
    return render(request, 'consultations/book.html', context)

@login_required
def my_bookings(request):
    """View user's consultation bookings"""
    bookings = ConsultationBooking.objects.filter(user=request.user).order_by('-scheduled_date', '-scheduled_time')
    
    upcoming = bookings.filter(
        scheduled_date__gte=timezone.now().date(),
        status='confirmed'
    )
    past = bookings.filter(
        Q(scheduled_date__lt=timezone.now().date()) | Q(status='completed') | Q(status='cancelled')
    )
    
    context = {
        'upcoming': upcoming,
        'past': past,
    }
    return render(request, 'consultations/my_bookings.html', context)
@login_required
def cancel_booking(request, booking_id):
    """Cancel a consultation booking"""
    booking = get_object_or_404(ConsultationBooking, id=booking_id, user=request.user)
    
    if request.method == 'POST':
        booking.status = 'cancelled'
        booking.cancellation_reason = request.POST.get('reason', '')
        booking.save()
        messages.success(request, 'Your consultation has been cancelled successfully.')
        return redirect('consultations:my_bookings')
    
    return render(request, 'consultations/cancel_booking.html', {'booking': booking})


@login_required
def booking_detail(request, booking_id):
    """View consultation booking details"""
    booking = get_object_or_404(ConsultationBooking, id=booking_id, user=request.user)
    return render(request, 'consultations/booking_detail.html', {'booking': booking})



from zoomus import ZoomClient
import os

def generate_zoom_link(booking):
    """Generate Zoom meeting link for consultation"""
    try:
        client = ZoomClient(os.getenv('ZOOM_API_KEY'), os.getenv('ZOOM_API_SECRET'))
        
        # Create meeting
        meeting = client.meeting.create(
            user_id='me',
            topic=f"Consultation: {booking.topic}",
            type=2,  # Scheduled meeting
            start_time=f"{booking.scheduled_date}T{booking.scheduled_time}:00",
            duration=booking.duration,
            timezone='Africa/Nairobi',
            settings={
                'join_before_host': True,
                'mute_upon_entry': True,
                'waiting_room': False,
            }
        )
        
        return meeting['join_url']
    except Exception as e:
        print(f"Error creating Zoom meeting: {e}")
        return None