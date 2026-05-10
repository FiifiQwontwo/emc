from .views import registerView, ListRegistrationsView
from django.urls import path

app_name = 'registration'

urlpatterns = [
    path('register/', registerView, name='register_url'),
    path('list/', ListRegistrationsView, name='list_register_url'),
]