from django.urls import path
from .views import terms_condition, privacy, terms_add, List_Terms

app_name='terms'

urlpatterns=[

    path('terms/<str:filename>/', terms_condition, name='terms_and_conditions_url'),
    path('privacy/<str:filename>/', privacy, name='privacy_url'),
    path('add/', terms_add, name='add_terms_url'),
    path('list/', List_Terms, name='list_terms_url'),


]