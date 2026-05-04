from django import forms
from django.contrib.auth.forms import UserChangeForm, PasswordChangeForm
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import CustomUser, SupportTicket, TicketReply
import re
import uuid


class CustomSignupForm(forms.Form):
    """Custom signup form with Kenyan phone number validation for AllAuth"""
    
    full_name = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow focus:ring-4 focus:ring-binance-yellow/10 transition-all duration-300',
            'placeholder': 'John Mwaniki',
        }),
        error_messages={'required': 'Full name is required'}
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow focus:ring-4 focus:ring-binance-yellow/10 transition-all duration-300',
            'placeholder': 'you@example.com'
        })
    )
    
    phone_number = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow focus:ring-4 focus:ring-binance-yellow/10 transition-all duration-300',
            'placeholder': '+254712345678'
        })
    )
    
    telegram_id = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow focus:ring-4 focus:ring-binance-yellow/10 transition-all duration-300',
            'placeholder': '@username (optional)'
        })
    )
    
    password1 = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow focus:ring-4 focus:ring-binance-yellow/10 transition-all duration-300',
            'placeholder': 'Create a strong password'
        })
    )
    
    password2 = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow focus:ring-4 focus:ring-binance-yellow/10 transition-all duration-300',
            'placeholder': 'Confirm your password'
        })
    )
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if not phone:
            raise forms.ValidationError('Phone number is required')
        
        # Format phone number
        phone = re.sub(r'[\s\(\)\-]', '', phone)
        if phone.startswith('0'):
            phone = '+254' + phone[1:]
        elif phone.startswith('254'):
            phone = '+' + phone
        elif not phone.startswith('+'):
            phone = '+254' + phone
        
        pattern = r'^\+254[0-9]{9}$'
        if not re.match(pattern, phone):
            raise forms.ValidationError('Enter a valid Kenyan phone number (+254XXXXXXXXX or 07XXXXXXXX)')
        
        if CustomUser.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError('This phone number is already registered')
        
        return phone
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError('Email is required')
        
        try:
            validate_email(email)
        except ValidationError:
            raise forms.ValidationError('Enter a valid email address')
        
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('A user with this email already exists')
        
        return email
    
    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        
        if len(password) < 8:
            raise forms.ValidationError('Password must be at least 8 characters long')
        
        if not any(char.isupper() for char in password):
            raise forms.ValidationError('Password must contain at least one uppercase letter')
        
        if not any(char.isdigit() for char in password):
            raise forms.ValidationError('Password must contain at least one number')
        
        if not any(char in '!@#$%^&*()_+-=[]{}|;:,.<>?' for char in password):
            raise forms.ValidationError('Password must contain at least one special character')
        
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Passwords do not match')
        
        return cleaned_data
    
    def signup(self, request, user):
        """Required by AllAuth - saves custom fields"""
        user.full_name = self.cleaned_data['full_name']
        user.phone_number = self.cleaned_data['phone_number']
        user.telegram_id = self.cleaned_data.get('telegram_id', '')
        user.referral_code = str(uuid.uuid4())[:8].upper()
        user.save()
        return user


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['full_name', 'phone_number', 'telegram_id', 'bio', 'profile_picture']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'placeholder': 'Your full name'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'placeholder': '+254712345678'
            }),
            'telegram_id': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'placeholder': '@username'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'rows': 4,
                'placeholder': 'Tell us about your trading experience...'
            }),
            'profile_picture': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'accept': 'image/*'
            })
        }
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if phone:
            phone = re.sub(r'[\s\(\)\-]', '', phone)
            if phone.startswith('0'):
                phone = '+254' + phone[1:]
            elif phone.startswith('254'):
                phone = '+' + phone
            elif not phone.startswith('+'):
                phone = '+254' + phone
            
            pattern = r'^\+254[0-9]{9}$'
            if not re.match(pattern, phone):
                raise forms.ValidationError('Enter a valid Kenyan phone number (+254XXXXXXXXX or 07XXXXXXXX)')
            
            if CustomUser.objects.exclude(id=self.instance.id).filter(phone_number=phone).exists():
                raise forms.ValidationError('This phone number is already registered to another account')
        return phone
    
    def clean_telegram_id(self):
        telegram_id = self.cleaned_data.get('telegram_id')
        if telegram_id and not telegram_id.startswith('@'):
            telegram_id = '@' + telegram_id
        return telegram_id


class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'placeholder': '••••••••'
            })


class SupportTicketForm(forms.ModelForm):
    class Meta:
        model = SupportTicket
        fields = ['subject', 'message', 'priority', 'attachment']
        widgets = {
            'subject': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'placeholder': 'Brief summary of your issue'
            }),
            'message': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300',
                'rows': 6,
                'placeholder': 'Please provide detailed information about your issue...'
            }),
            'priority': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300'
            }),
            'attachment': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 bg-binance-card border-2 border-binance-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-binance-yellow transition-all duration-300'
            })
        }


class NotificationSettingsForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['email_notifications', 'telegram_notifications', 'sms_notifications']
        widgets = {
            'email_notifications': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-binance-yellow focus:ring-binance-yellow border-binance-border rounded'
            }),
            'telegram_notifications': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-binance-yellow focus:ring-binance-yellow border-binance-border rounded'
            }),
            'sms_notifications': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-binance-yellow focus:ring-binance-yellow border-binance-border rounded'
            })
        }