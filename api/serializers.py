from rest_framework import serializers
from accounts.models import CustomUser
from signals.models import TradeSignal
from consultations.models import ConsultationBooking

class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    subscription_status = serializers.SerializerMethodField()
    days_until_expiry = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'full_name', 'phone_number', 'telegram_id',
            'subscription_plan', 'subscription_status', 'days_until_expiry',
            'win_rate', 'total_signals_received', 'successful_trades',
            'profile_picture', 'bio', 'date_joined'
        ]
        read_only_fields = ['email', 'date_joined']
    
    def get_subscription_status(self, obj):
        return obj.get_subscription_status()
    
    def get_days_until_expiry(self, obj):
        return obj.days_until_expiry()

class TradeSignalSerializer(serializers.ModelSerializer):
    """Serializer for TradeSignal model"""
    signal_type_display = serializers.CharField(source='get_signal_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    time_ago = serializers.SerializerMethodField()
    
    class Meta:
        model = TradeSignal
        fields = [
            'id', 'coin_pair', 'signal_type', 'signal_type_display',
            'entry_price', 'tp1', 'tp2', 'tp3', 'stop_loss',
            'rationale', 'status', 'status_display', 'created_at',
            'expires_at', 'time_ago'
        ]
        read_only_fields = ['created_at', 'expires_at']
    
    def get_time_ago(self, obj):
        from django.utils import timezone
        from django.utils.timesince import timesince
        return timesince(obj.created_at, timezone.now())

class ConsultationBookingSerializer(serializers.ModelSerializer):
    """Serializer for ConsultationBooking model"""
    consultation_type_display = serializers.CharField(source='get_consultation_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = ConsultationBooking
        fields = [
            'id', 'consultation_type', 'consultation_type_display',
            'scheduled_date', 'scheduled_time', 'duration', 'topic',
            'description', 'status', 'status_display', 'price',
            'discount_applied', 'final_price', 'zoom_link', 'created_at'
        ]
        read_only_fields = ['price', 'discount_applied', 'final_price', 'zoom_link', 'created_at']