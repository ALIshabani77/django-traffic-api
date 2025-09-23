from django.urls import path
from .views import CarListViewByColor,HeavyVehiclesOnNarrowRoadsView

urlpatterns = [
    path('cars/<str:color>/', CarListViewByColor.as_view(), name='car-list-by-color'),
    path('violator-heavy-vehicles/', HeavyVehiclesOnNarrowRoadsView.as_view(), name='violator-heavy-vehicles'),
]