from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/plan/<slug:slug>/', views.checkout_plan_direct, name='checkout_plan_direct'),
    path('checkout/consultation/<int:booking_id>/', views.checkout_consultation, name='checkout_consultation'),
    path('status/<str:transaction_id>/', views.payment_status, name='payment_status'),
    path('success/', views.payment_success, name='success'),
    path('cancelled/', views.payment_cancelled, name='cancelled'),
    path('mpesa-callback/', views.mpesa_callback, name='mpesa_callback'),
]