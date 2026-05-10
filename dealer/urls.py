from django.urls import path
from .views import dealer_dashboard


app_name = 'dealer'

urlpatterns = [
    path('dashboard/', dealer_dashboard, name='dealer_dashboard_url'),
]