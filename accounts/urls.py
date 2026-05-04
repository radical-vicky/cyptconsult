from django.urls import path
from . import views
from allauth.account.views import LoginView, LogoutView, SignupView, PasswordResetView, PasswordResetDoneView, PasswordResetFromKeyView, PasswordResetFromKeyDoneView, EmailVerificationSentView, ConfirmEmailView

app_name = 'accounts'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_view, name='profile_edit'),
    path('password/change/', views.change_password, name='password_change'),
    path('security/', views.security_settings, name='security'),
    path('delete/', views.delete_account, name='delete_account'),
    path('notifications/', views.notification_settings, name='notifications'),
    path('support/', views.support_tickets, name='support_tickets'),
    path('support/<int:ticket_id>/', views.support_ticket_detail, name='support_ticket_detail'),
    path('referral/', views.referral_program, name='referral'),
    path('activity/', views.activity_log, name='activity_log'),
    path('login/', views.CustomLoginView.as_view(), name='account_login'),
    path('logout/', LogoutView.as_view(), name='account_logout'),
    path('signup/', views.CustomSignupView.as_view(), name='account_signup'),
    path('password/reset/', PasswordResetView.as_view(), name='account_reset_password'),
    path('password/reset/done/', PasswordResetDoneView.as_view(), name='account_reset_password_done'),
    path('password/reset/key/<uidb36>/<key>/', PasswordResetFromKeyView.as_view(), name='account_reset_password_from_key'),
    path('password/reset/key/done/', PasswordResetFromKeyDoneView.as_view(), name='account_reset_password_from_key_done'),
    path('confirm-email/', EmailVerificationSentView.as_view(), name='account_email_verification_sent'),
    path('confirm-email/<str:key>/', ConfirmEmailView.as_view(), name='account_confirm_email'),
]