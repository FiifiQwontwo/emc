from django.urls import path
from .views import dashboard


app_name = 'customer'

urlpatterns = [
    path('dashboard/', dashboard, name='customer_dashboard_url'),
]