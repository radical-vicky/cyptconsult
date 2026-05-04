from django import forms
from .models import EducationalContent

class EducationalContentForm(forms.ModelForm):
    """Form for creating/editing educational content (admin only)"""
    
    class Meta:
        model = EducationalContent
        fields = [
            'title', 'slug', 'content_type', 'description', 
            'content', 'video_url', 'thumbnail', 'category', 
            'is_free', 'is_published'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg',
                'placeholder': 'Title of the resource'
            }),
            'slug': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg',
                'placeholder': 'url-friendly-slug'
            }),
            'content_type': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg',
                'rows': 3
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg font-mono',
                'rows': 15,
                'placeholder': 'HTML content here...'
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg',
                'placeholder': 'https://youtube.com/watch?v=...'
            }),
            'thumbnail': forms.ClearableFileInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg'
            }),
            'category': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg',
                'placeholder': 'e.g., Beginners, Technical Analysis'
            }),
            'is_free': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-emerald-600 focus:ring-emerald-500'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-emerald-600 focus:ring-emerald-500'
            }),
        }