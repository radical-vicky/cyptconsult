from django.db import models
from django.utils import timezone
from cloudinary.models import CloudinaryField
from accounts.models import CustomUser

class TradeSignal(models.Model):
    SIGNAL_TYPES = (
        ('LONG', 'Long (Buy)'),
        ('SHORT', 'Short (Sell)'),
    )
    
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('ACTIVE', 'Active'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('HIT_TP1', 'Take Profit 1 Hit'),
        ('HIT_TP2', 'Take Profit 2 Hit'),
        ('HIT_TP3', 'Take Profit 3 Hit'),
        ('STOP_LOSS', 'Stop Loss Hit'),
    )
    
    RISK_LEVELS = (
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
    )
    
    # Basic Signal Info
    coin_pair = models.CharField(max_length=20, help_text="e.g., BTC/USDT, ETH/USDT")
    signal_type = models.CharField(max_length=10, choices=SIGNAL_TYPES, default='LONG')
    entry_price = models.DecimalField(max_digits=20, decimal_places=8, help_text="Entry price for the trade")
    
    # Take Profit Levels
    tp1 = models.DecimalField(max_digits=20, decimal_places=8, blank=True, null=True, help_text="Take Profit 1")
    tp2 = models.DecimalField(max_digits=20, decimal_places=8, blank=True, null=True, help_text="Take Profit 2")
    tp3 = models.DecimalField(max_digits=20, decimal_places=8, blank=True, null=True, help_text="Take Profit 3")
    
    # Stop Loss
    stop_loss = models.DecimalField(max_digits=20, decimal_places=8, help_text="Stop loss price")
    
    # Additional Info
    rationale = models.TextField(help_text="Reasoning behind this signal", blank=True)
    risk_level = models.CharField(max_length=10, choices=RISK_LEVELS, default='MEDIUM')
    leverage = models.IntegerField(default=1, help_text="Leverage used (1 for spot trading)")
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='created_signals')
    
    # Chart Media Fields (NEW - to fix admin error)
    chart_image = CloudinaryField('Chart Image', blank=True, null=True, help_text="Upload chart image")
    chart_video = CloudinaryField('Chart Video', blank=True, null=True, resource_type='video', help_text="Upload chart video")
    chart_url = models.URLField('Chart URL', blank=True, null=True, help_text="External chart link")
    
    # Performance Tracking
    actual_exit_price = models.DecimalField(max_digits=20, decimal_places=8, blank=True, null=True)
    profit_percentage = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Trade Signal'
        verbose_name_plural = 'Trade Signals'
    
    def __str__(self):
        return f"{self.coin_pair} - {self.signal_type} - {self.entry_price}"
    
    def calculate_profit_percentage(self):
        """Calculate profit percentage based on entry and exit prices"""
        if self.actual_exit_price and self.entry_price:
            if self.signal_type == 'LONG':
                profit = float(self.actual_exit_price) - float(self.entry_price)
                percentage = (profit / float(self.entry_price)) * 100
            else:  # SHORT
                profit = float(self.entry_price) - float(self.actual_exit_price)
                percentage = (profit / float(self.entry_price)) * 100
            return round(percentage, 2)
        return None
    
    def save(self, *args, **kwargs):
        if self.actual_exit_price:
            self.profit_percentage = self.calculate_profit_percentage()
        super().save(*args, **kwargs)