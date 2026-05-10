from django.urls import path
from .views import add_spare_part, dealer_spare_parts, spare_part_detail,  dealer_orders, customer_orders, list_spareParts


app_name = 'spareparts'

urlpatterns = [
    path('spare/list/', dealer_spare_parts, name='dealer_spare_parts_url'),
    path('spare_parts/add/', add_spare_part, name='add_spare_parts_url'),

    path('dealer/', dealer_orders, name='dealer_orders_spare_parts_url'),
    path('list/', list_spareParts, name='list_spare_parts_url'),
    path('customer/', customer_orders, name='customer_orders_spare_parts_url'),
    path('<slug:slug>/', spare_part_detail, name='details_spare_parts_url'),
]