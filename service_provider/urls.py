from django.urls import path
from .views import dashboard


app_name = 'service_provider'

urlpatterns = [
    path('dashboard/', dashboard, name='service_provider_dashboard_url'),
]