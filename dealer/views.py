import requests
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.http import urlencode

from city.models import City
from dealer.models import Dealer


# Create your views here.

def dealer_dashboard(request):
    return render(request, 'dealer/dashboard.html')


@login_required
def list_dealers(request):
    user = request.user

    if not (user.is_superuser or hasattr(user, 'customer')):
        messages.error(request, "Access denied. Only customers or admins can view dealers.")
        next_url = request.get_full_path()
        login_url = reverse('customuser:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    city_filter = request.GET.get('city')
    dealers = Dealer.objects.all()

    if city_filter:
        dealers = dealers.filter(city__id=city_filter)

    dealers = dealers.order_by('-created_at')
    paginator = Paginator(dealers, 20)
    page_num = request.GET.get('page', 1)
    try:
        page = paginator.page(page_num)
    except EmptyPage:
        page = paginator.page(1)

    cities = City.objects.all()
    context = {
        'list': page,
        'cities': cities,
        'selected_city': city_filter,
    }
    return render(request, 'dealer/all_dealers.html', context)


@login_required
def geolocate_dealers(request):
    lat = request.GET.get('lat')
    lon = request.GET.get('lon')

    if not lat or not lon:
        return JsonResponse({'html': "<p>Unable to detect location.</p>"})

    try:
        geo_url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}"
        response = requests.get(geo_url)
        data = response.json()
        city_name = data.get('address', {}).get('city') or data.get('address', {}).get('town')
    except Exception:
        city_name = None

    if not city_name:
        html = "<p>Could not detect your city.</p>"
        return JsonResponse({'html': html})

    city_obj = City.objects.filter(name__icontains=city_name).first()

    if city_obj:
        dealers = Dealer.objects.filter(city=city_obj).order_by('-created_at')
    else:
        dealers = Dealer.objects.none()

    paginator = Paginator(dealers, 20)
    page = paginator.page(1)

    html = render_to_string('dealer/partials/dealer_list.html', {'list': page})
    return JsonResponse({'html': html})

#
# def dealer_detail(request, slug):
#     dealer = get_object_or_404(Dealer, slug=slug)
#
#
#     services = ServiceOffering.objects.filter(service_provider=dealer.serviceprovider)
#     products = CarProducts.objects.filter(dealer=dealer)
#     spare_parts = SparePart.objects.filter(dealer=dealer)
#
#     context = {
#         'dealer': dealer,
#         'services': services,
#         'spare_parts': spare_parts,
#         'products': products,
#         'reviews': dealer.reviews.all() if hasattr(dealer, 'reviews') else []
#     }
#     return render(request, 'dealer/dealer_detail.html', context)
