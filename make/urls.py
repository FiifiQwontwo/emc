from django.urls import path
from .views import ListMakes, add_makes, make_details, ScrapeMakesView


app_name = 'make'

urlpatterns = [
    path('list/', ListMakes, name='list_makes_url'),
    path('add/', add_makes, name='add_make_url'),
    path('scr/', ScrapeMakesView.as_view(), name='scrape_make_url'),

]