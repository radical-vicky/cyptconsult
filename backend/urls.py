
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.views.static import serve
from django.contrib.staticfiles.views import serve as static_serve
import os
from core.views import custom_google_login, home,plans

# Import views from accounts app
from accounts import views as accounts_views

urlpatterns = [
    # Admin
    
    path('admin/', admin.site.urls),
    
    # Authentication URLs (django-allauth)
    path('accounts/', include('allauth.urls')),
    path('accounts/google/login/', custom_google_login, name='google_login'),
    
    # Custom account URLs
    path('accounts/', include('accounts.urls')),
    
    # Home page
    path('', home, name='home'), 
    
    # Subscription Plans
    path('plans/', plans, name='plans'),
    
    # Signal Routes
    path('signals/', include('signals.urls')),
    
    # Consultation Booking
    path('consultations/', include('consultations.urls')),
    
    # Educational Resources
    path('resources/', include('resources.urls')),
    
    # Support & Help
    path('support/', accounts_views.support_tickets, name='support'),
    path('faq/', TemplateView.as_view(template_name='faq.html'), name='faq'),
    path('contact/', TemplateView.as_view(template_name='contact.html'), name='contact'),
    
    # Legal Pages
    path('privacy/', TemplateView.as_view(template_name='privacy.html'), name='privacy'),
    path('terms/', TemplateView.as_view(template_name='terms.html'), name='terms'),
    path('refund/', TemplateView.as_view(template_name='refund.html'), name='refund'),
    
    # Payment Routes
    path('payments/', include('payments.urls')),
    
    # API Routes
    path('api/', include('api.urls')),
    
    # Dashboard Routes
    path('dashboard/', accounts_views.dashboard, name='dashboard'),
    
    # Profile Routes
    path('profile/', accounts_views.profile_view, name='profile'),
    path('profile/edit/', accounts_views.profile_view, name='profile_edit'),
    path('profile/security/', accounts_views.security_settings, name='security'),
    path('profile/delete/', accounts_views.delete_account, name='delete_account'),
    
    # Password Management
    path('password/change/', accounts_views.change_password, name='password_change'),
    
    # Verification Routes
    path('verify-email/', TemplateView.as_view(template_name='verify_email.html'), name='verify_email'),
    path('verification-sent/', TemplateView.as_view(template_name='verification_sent.html'), name='verification_sent'),
    
    # Referral
    path('referral/', accounts_views.referral_program, name='referral'),
    
    # Error Pages
    path('403/', TemplateView.as_view(template_name='403.html'), name='403'),
    path('404/', TemplateView.as_view(template_name='404.html'), name='404'),
    path('500/', TemplateView.as_view(template_name='500.html'), name='500'),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler403 = 'accounts.views.custom_403_view'
handler404 = 'accounts.views.custom_404_view'
handler500 = 'accounts.views.custom_500_view'