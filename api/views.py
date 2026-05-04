from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from django.contrib.auth import authenticate
from signals.models import TradeSignal
from consultations.models import ConsultationBooking
from accounts.models import CustomUser
from .serializers import TradeSignalSerializer, ConsultationBookingSerializer, UserSerializer

class TradeSignalViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for trade signals"""
    serializer_class = TradeSignalSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = TradeSignal.objects.filter(status='active')
    
    def get_queryset(self):
        queryset = TradeSignal.objects.filter(status='active')
        
        # Filter by coin pair if provided
        coin_pair = self.request.query_params.get('coin_pair')
        if coin_pair:
            queryset = queryset.filter(coin_pair__icontains=coin_pair)
        
        # Filter by signal type
        signal_type = self.request.query_params.get('signal_type')
        if signal_type:
            queryset = queryset.filter(signal_type=signal_type)
        
        return queryset.order_by('-created_at')
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get user's signal history"""
        signals = TradeSignal.objects.all().order_by('-created_at')
        page = self.paginate_queryset(signals)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(signals, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def performance(self, request):
        """Get signal performance statistics"""
        total_signals = TradeSignal.objects.count()
        active_signals = TradeSignal.objects.filter(status='active').count()
        hit_tp = TradeSignal.objects.filter(status='hit_tp').count()
        stopped = TradeSignal.objects.filter(status='stopped').count()
        
        data = {
            'total_signals': total_signals,
            'active_signals': active_signals,
            'hit_take_profit': hit_tp,
            'stopped_out': stopped,
            'win_rate': round((hit_tp / total_signals * 100) if total_signals > 0 else 0, 2)
        }
        return Response(data)

class ConsultationBookingViewSet(viewsets.ModelViewSet):
    """ViewSet for consultation bookings"""
    serializer_class = ConsultationBookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = ConsultationBooking.objects.none()  # Initial empty queryset
    
    def get_queryset(self):
        return ConsultationBooking.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        # Calculate price based on consultation type
        consultation_type = serializer.validated_data.get('consultation_type')
        if consultation_type == '30min':
            price = 25
        else:
            price = 45
        
        # Apply discount based on subscription
        user = self.request.user
        discount = 0
        if user.subscription_plan == 'premium':
            discount = 20
        elif user.subscription_plan == 'vip':
            discount = 50
        
        final_price = price - (price * discount / 100)
        
        serializer.save(user=self.request.user, price=final_price)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a booking"""
        booking = self.get_object()
        if booking.status == 'cancelled':
            return Response({'error': 'Booking already cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        
        booking.status = 'cancelled'
        booking.save()
        return Response({'message': 'Booking cancelled successfully'})
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming bookings"""
        from django.utils import timezone
        bookings = self.get_queryset().filter(
            scheduled_date__gte=timezone.now().date(),
            status='confirmed'
        ).order_by('scheduled_date', 'scheduled_time')
        serializer = self.get_serializer(bookings, many=True)
        return Response(serializer.data)

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user profile"""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = CustomUser.objects.none()
    
    def get_queryset(self):
        return CustomUser.objects.filter(id=self.request.user.id)
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """Get current user's profile"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put'])
    def update_profile(self, request):
        """Update user profile"""
        user = request.user
        serializer = self.get_serializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get user statistics"""
        user = request.user
        data = {
            'total_signals': user.total_signals_received,
            'successful_trades': user.successful_trades,
            'win_rate': user.win_rate,
            'subscription_plan': user.subscription_plan,
            'subscription_status': user.get_subscription_status(),
            'days_until_expiry': user.days_until_expiry(),
            'total_consultations': user.total_consultations,
            'referral_earnings': str(user.referral_earnings),
        }
        return Response(data)

class CustomAuthToken(ObtainAuthToken):
    """Custom auth token view"""
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'email': user.email,
            'full_name': user.full_name,
            'subscription_plan': user.subscription_plan,
        })