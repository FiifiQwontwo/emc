from django.urls import path
from .views import city_add, ListCities


app_name = 'city'

urlpatterns = [
    path('add/', city_add, name='add_city_url'),
    path('list/', ListCities, name='list_city_url'),
]