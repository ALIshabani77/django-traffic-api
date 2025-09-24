from django.urls import path
from .views import CarListViewByColor,HeavyVehiclesOnNarrowRoadsView,TollCalculationView,OwnerListCreateView,CarListCreateView, CarsByOwnerAgeView

urlpatterns = [
    path('cars/owner-over-70/', CarsByOwnerAgeView.as_view(), name='cars-owner-over-70'),
    path('cars/<str:color>/', CarListViewByColor.as_view(), name='car-list-by-color'),
    path('violator-heavy-vehicles/', HeavyVehiclesOnNarrowRoadsView.as_view(), name='violator-heavy-vehicles'),
    path('calculate-toll/', TollCalculationView.as_view(), name='calculate-toll'),
    path('owners/', OwnerListCreateView.as_view(), name='owner-list-create'),
    path('cars/', CarListCreateView.as_view(), name='car-list-create'),
    

]   
