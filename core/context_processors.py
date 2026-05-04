from django.conf import settings

def site_settings(request):
    """Context processor to add site-wide settings to templates"""
    return {
        'SITE_NAME': 'CryptoConsult',
        'SITE_URL': getattr(settings, 'SITE_URL', 'http://localhost:8000'),
        'DEBUG': settings.DEBUG,
        'YEAR': 2026,
    }