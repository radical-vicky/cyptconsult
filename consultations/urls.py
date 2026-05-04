from django.urls import path
from . import views

app_name = 'consultations'

urlpatterns = [
    path('book/', views.book_consultation, name='book'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel'),
    path('<int:booking_id>/', views.booking_detail, name='detail'),  # Add this line
]