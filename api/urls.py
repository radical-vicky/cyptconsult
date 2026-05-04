from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('signals', views.TradeSignalViewSet, basename='api-signals')
router.register('bookings', views.ConsultationBookingViewSet, basename='api-bookings')
router.register('user', views.UserViewSet, basename='api-user')

app_name = 'api'

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', include('rest_framework.urls')),
]