from django import forms
from .models import ConsultationBooking, Expert
from django.utils import timezone


class ConsultationBookingForm(forms.ModelForm):
    class Meta:
        model = ConsultationBooking
        fields = ['expert', 'consultation_type', 'scheduled_date', 'scheduled_time', 'topic', 'description']
        widgets = {
            'expert': forms.Select(attrs={
                'class': 'w-full px-4 py-2 bg-[#2B3139] border border-[#3B4249] rounded-lg focus:outline-none focus:border-[#F0B90B] text-gray-300'
            }),
            'consultation_type': forms.Select(attrs={
                'class': 'w-full px-4 py-2 bg-[#2B3139] border border-[#3B4249] rounded-lg focus:outline-none focus:border-[#F0B90B] text-gray-300'
            }),
            'scheduled_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full px-4 py-2 bg-[#2B3139] border border-[#3B4249] rounded-lg focus:outline-none focus:border-[#F0B90B] text-gray-300'
            }),
            'scheduled_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'w-full px-4 py-2 bg-[#2B3139] border border-[#3B4249] rounded-lg focus:outline-none focus:border-[#F0B90B] text-gray-300'
            }),
            'topic': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 bg-[#2B3139] border border-[#3B4249] rounded-lg focus:outline-none focus:border-[#F0B90B] text-gray-300',
                'placeholder': 'What would you like to discuss?'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 bg-[#2B3139] border border-[#3B4249] rounded-lg focus:outline-none focus:border-[#F0B90B] text-gray-300',
                'rows': 4,
                'placeholder': 'Additional details about your consultation needs...'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['expert'].queryset = Expert.objects.filter(is_available=True)
        self.fields['expert'].label = "Select Expert"
        self.fields['expert'].empty_label = "Choose an expert"
    
    def clean_scheduled_date(self):
        date = self.cleaned_data.get('scheduled_date')
        if date and date < timezone.now().date():
            raise forms.ValidationError('Consultation date cannot be in the past')
        return date
    
    def clean_scheduled_time(self):
        time = self.cleaned_data.get('scheduled_time')
        if time:
            hour = time.hour
            if hour < 8 or hour > 20:
                raise forms.ValidationError('Consultation time must be between 8:00 AM and 8:00 PM')
        return time