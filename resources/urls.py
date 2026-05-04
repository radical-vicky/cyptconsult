from django.urls import path
from . import views

app_name = 'resources'

urlpatterns = [
    path('', views.resource_list, name='list'),
    path('<slug:slug>/', views.resource_detail, name='detail'),
    path('category/<str:category>/', views.resource_list, name='by_category'),
    path('search/', views.search_resources, name='search'),
]