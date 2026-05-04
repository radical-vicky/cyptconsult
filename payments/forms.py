from django import forms

class PaymentForm(forms.Form):
    payment_method = forms.ChoiceField(
        choices=[
            ('mpesa', 'M-Pesa'),
            ('stripe', 'Credit/Debit Card'),
            ('paypal', 'PayPal'),
        ],
        widget=forms.RadioSelect(attrs={
            'class': 'payment-method-radio'
        })
    )
    
    phone_number = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500',
            'placeholder': '+254712345678'
        })
    )
    
    def clean_phone_number(self):
        payment_method = self.cleaned_data.get('payment_method')
        phone = self.cleaned_data.get('phone_number')
        
        if payment_method == 'mpesa' and not phone:
            raise forms.ValidationError('Phone number is required for M-Pesa payments')
        
        return phone