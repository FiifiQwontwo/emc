from django.urls import path
from .views import id_add, ListIDs


app_name = 'id'

urlpatterns = [
    path('list/', ListIDs, name='list_ids_url'),
    path('add/', id_add, name='add_id_url'),


]