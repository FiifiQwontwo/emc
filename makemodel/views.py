from urllib.parse import urlencode

from MySQLdb import IntegrityError
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from makemodel.forms import VehicleForm
from makemodel.models import Vehicle


# Create your views here.

# Create your views here.
def ListVehicles(request):
    dis = Vehicle.objects.all().order_by('id')
    clipage = Paginator(dis, 10)
    page_num = request.GET.get('page', 1)
    try:
        page = clipage.page(page_num)
    except EmptyPage:
        page = clipage.page(1)

    context = {
        'dis': page
    }
    return render(request, 'models/list.html', context)


def add_vehicle(request):
    user = request.user

    if not user.is_superuser:
        messages.error(request, "Access denied. Only admins can add vehicles.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    if request.method == 'POST':
        form = VehicleForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                model_add = form.save(commit=False)
                model_add.save()
                messages.success(request, "Model added successfully.")
                return redirect('makemodel:list_models_url')
            except IntegrityError as e:
                messages.error(request, f'An error occurred while adding a course: {e}')
        else:
            messages.error(request, 'Invalid form data. Please check the fields.')
    else:
        form = VehicleForm()
    context = {'form': form}
    print(form.errors)
    return render(request, 'models/add.html', context)


# use slug instead of PK
def update_vehicle(request, pk):
    user = request.user

    if not user.is_superuser:
        messages.error(request, "Access denied. Only admins can update vehicles.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    context = {}
    obj = get_object_or_404(VehicleForm, pk=pk)
    form = VehicleForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        return redirect('makemodel:list_models_url')
    context['form'] = form
    return render(request, 'models/update.html', context)


def delete_vehicle(request, pk):
    user = request.user

    if not user.is_superuser:
        messages.error(request, "Access denied. Only admins can delete vehicles.")
        next_url = request.get_full_path()
        login_url = reverse('customuser:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    ins = get_object_or_404(Vehicle, pk=pk)

    if request.method == 'POST':
        try:
            ins.delete()
            messages.success(request, f"The   '{ins.model_name}' has been successfully deleted.")
        except Exception as e:
            messages.error(request, f"Error deleting models: {e}")
        return redirect('makemodel:list_models_url')

    return redirect('makemodel:list_models_url')
