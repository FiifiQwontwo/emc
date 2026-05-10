from django.urls import path
from .views import list_services, service_offering_list, service_offering_add


app_name = 'service'

urlpatterns = [
    path('list/', list_services, name='list_service_url'),
    path('offering/', service_offering_list, name='service_offering_list_url'),
    path('new/', service_offering_add, name='service_offering_add_url'),


]


