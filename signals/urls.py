# signals/urls.py
from django.urls import path
from . import views

app_name = 'signals'

urlpatterns = [
    path('', views.signal_list, name='list'),
    path('history/', views.signal_history, name='history'),  # Add this line
    path('<int:pk>/', views.signal_detail, name='detail'),
]