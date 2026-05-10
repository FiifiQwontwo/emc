from django.urls import path
from .views import ListVehicles, add_vehicle


app_name = 'makemodel'

urlpatterns = [
    path('list/', ListVehicles, name='list_models_url'),
    path('add/', add_vehicle, name='add_vehicle_url'),


]