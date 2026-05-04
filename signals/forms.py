# signals/forms.py
from django import forms
from .models import TradeSignal


class TradeSignalForm(forms.ModelForm):
    class Meta:
        model = TradeSignal
        fields = '__all__'
        widgets = {
            'coin_pair': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'BTC/USDT'}),
            'entry_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.00000001', 'step_size': '0.00000001'}),
            'tp1': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.00000001', 'step_size': '0.00000001'}),
            'tp2': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.00000001', 'step_size': '0.00000001'}),
            'tp3': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.00000001', 'step_size': '0.00000001'}),
            'stop_loss': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.00000001', 'step_size': '0.00000001'}),
            'rationale': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    # Add decimal field validation to limit to 8 decimal places
    def clean_entry_price(self):
        value = self.cleaned_data.get('entry_price')
        if value:
            # Round to 8 decimal places
            return round(value, 8)
        return value
    
    def clean_tp1(self):
        value = self.cleaned_data.get('tp1')
        if value:
            return round(value, 8)
        return value
    
    def clean_tp2(self):
        value = self.cleaned_data.get('tp2')
        if value:
            return round(value, 8)
        return value
    
    def clean_tp3(self):
        value = self.cleaned_data.get('tp3')
        if value:
            return round(value, 8)
        return value
    
    def clean_stop_loss(self):
        value = self.cleaned_data.get('stop_loss')
        if value:
            return round(value, 8)
        return value