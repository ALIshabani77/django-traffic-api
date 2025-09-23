from django.urls import path
from .views import CarListViewByColor

urlpatterns = [
    path('cars/<str:color>/', CarListViewByColor.as_view(), name='car-list-by-color'),
]