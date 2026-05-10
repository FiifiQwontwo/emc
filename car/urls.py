from django.urls import path
from .views import(
                   list_cars,
                   car_add,
                   add_car_image,
                   check_plate_number,
                   details_car,
                   update_car,
                   list_customer_cars
                   )




app_name = 'car'

urlpatterns = [
    path('list/', list_cars, name='car_list_url'),
    path('de/<slug:slug>/', details_car, name='car_details_url'),
    path('ud/<slug:slug>/', update_car, name='car_update_url'),
    path('add/', car_add, name='add_car_url'),
    path('is/', add_car_image, name='image_car_url'),
    path("cars/check-plate/", check_plate_number, name="check_plate_number"),
    path('customers/<slug:slug>/cars/', list_customer_cars, name='customer_cars'),
]