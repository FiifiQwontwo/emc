from django.urls import path
from .views import company_dashboard


app_name = 'company'

urlpatterns = [
    path('dashboard/', company_dashboard, name='company_dashboard_url'),
]