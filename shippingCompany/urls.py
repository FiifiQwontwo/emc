from django.urls import path
from .views import shipping_dashboard


app_name = 'shippingCompany'

urlpatterns = [
    path('dashboard/', shipping_dashboard, name='shipping_dashboard_url'),
]