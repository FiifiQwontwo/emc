from urllib.parse import urlencode
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.shortcuts import render, redirect
from django.urls import reverse
from .forms import CityForm
from .models import City


def ListCities(request):
    asd = City.objects.all().order_by('id')
    clipage = Paginator(asd, 10)
    page_num = request.GET.get('page', 1)
    try:
        page = clipage.page(page_num)
    except EmptyPage:
        page = clipage.page(1)

    context = {
        'asd': page
    }
    return render(request, 'cities/list.html', context)


# Create your views here.
def city_add(request):
    user = request.user

    if not user.is_authenticated:
        messages.error(request, "You must be logged in to add a car.")
        return redirect('custom_user:login_url')

    if not (user.is_superuser or hasattr(user, 'staff')):
        messages.error(request, "Access denied. Only  admins can add an ID.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    if request.method == 'POST':
        form = CityForm(request.POST, request.FILES)
        if form.is_valid():
            cities = form.save(commit=False)
            cities.created_by = request.user
            cities.save()

            messages.success(
                request,
                f"The City  has been successfully added."
            )
            return redirect('city:list_city_url')
        else:
            messages.error(request, 'Invalid form data. Please check the fields.')

    else:
        form = CityForm()

    return render(request, 'cities/add.html', {'form': form})
