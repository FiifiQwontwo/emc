from MySQLdb import IntegrityError
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import transaction
from django.http import HttpResponseServerError, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode
from auditlog.models import ActivityLog
from auditlog.helper import log_activity
from car.forms import CarRegistrationForm, CarImageRegistrationForm
from car.models import Car, CarImage
from customer.models import Customer

# Create your views here.
VIN_REGEX = r'^[A-HJ-NPR-Z0-9]{17}$'  # VIN format: 17 characters, excluding I, O, QVIN_REGEX = r'^[A-HJ-NPR-Z0-9]{#


# 17}$'  # VIN format: 17 characters, excluding I, O, Q

@login_required
def list_cars(request):
    user = request.user

    if user.is_staff or request.user.is_superuser:
        car_qs = Car.objects.all()
    elif hasattr(user, 'customer'):
        car_qs = Car.objects.filter(customer=user.customer)
    else:
        car_qs = Car.objects.none()

    car_qs = car_qs.order_by('-id')

    paginator = Paginator(car_qs, 10)
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    context = {'cars': page_obj}

    return render(request, 'car/all_cars.html', context)


def car_add(request):
    user = request.user

    if not user.is_authenticated:
        messages.error(request, "You must be logged in to add a car.")
        return redirect('custom_user:login_url')

    if not (user.is_superuser or hasattr(user, 'customer')):
        messages.error(request, "Access denied. Only customers or admins can add a car.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    try:
        customer = Customer.objects.get(user=user)
    except Customer.DoesNotExist:
        messages.error(request, 'You must be a customer to add a car.')
        return redirect('custom_user:login_url')

    if request.method == 'POST':
        form = CarRegistrationForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                with transaction.atomic():

                    car = form.save(commit=False)
                    car.customer = customer
                    car.save()

                    transaction.on_commit(lambda: log_activity(
                        request=request,
                        action="create",
                        model_name="Car",
                        object_id=str(car.id),
                        description=f"Added new car {car.license_plate}"
                    ))

                    messages.success(request, f"The car '{car.license_plate}' has been successfully added.")
                    return redirect('car:car_list_url')

            except Exception as e:

                log_activity(
                    request=request,
                    action="create",
                    model_name="Car",
                    description=f"Failed attempt to add car: {str(e)}"
                )
                messages.error(request, "Something went wrong. Please try again.")

        else:

            log_activity(
                request=request,
                action="create",
                model_name="Car",
                description=f"Invalid form submission: {form.errors}"
            )
            messages.error(request, 'Invalid form data. Please check the fields.')

    else:
        form = CarRegistrationForm()

    return render(request, 'car/add.html', {'form': form})


def add_car_image(request):
    user = request.user
    if not (user.is_superuser or hasattr(user, 'customer')):
        messages.error(request, "Access denied. Only customers,  or admins can add  car image.")
        next_url = request.get_full_path()
        login_url = reverse('customuser:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    try:
        cust = Customer.objects.get(user=request.user)
    except Customer.DoesNotExist:
        messages.error(request, 'You must be a customer')
        return redirect('customuser:login_url')
    if request.method == 'POST':
        form = CarImageRegistrationForm(request.POST, request.FILES)
        form.fields['car'].queryset = Car.objects.filter(customer=cust)
        if form.is_valid():
            try:
                car_add = form.save(commit=False)
                car_add.save()
                messages.success(request, "Car Image added successfully.")
                return redirect('car:car_list_url')
            except IntegrityError as e:
                messages.error(request, f'An error occurred while adding a car: {e}')
        else:
            messages.error(request, 'Invalid form data. Please check the fields.')
    else:
        form = CarImageRegistrationForm()
        form.fields['car'].queryset = Car.objects.filter(customer=cust)
    context = {'form': form}
    return render(request, 'car/add_image.html', context)


def details_car(request, slug):
    user = request.user

    if not (user.is_staff or hasattr(user, 'customer') or hasattr(user, 'dealer') or hasattr(user, 'serviceprovider')):
        messages.error(request, "Access denied. Only customers, dealers, service providers, or admins can view car "
                                "details.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    car = get_object_or_404(Car, slug=slug)
    activity_logs = ActivityLog.objects.filter(
        model_name="Car",
        object_id=str(car.id)
    ).order_by('-created_at')

    context = {
        'car': car,
        'activity_logs': activity_logs
    }

    return render(request, 'car/details.html', context)


def delete_car(request, slug):
    user = request.user

    if not (user.is_superuser or hasattr(user, 'customer')):
        messages.error(request, "Access denied. Only customers, or admins can delete car .")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    ins = get_object_or_404(Car, slug=slug)

    if request.method == 'POST':
        try:
            ins.delete()
            messages.success(request, f"The  car  '{ins.plate_number}' has been successfully deleted.")
        except Exception as e:
            messages.error(request, f"Error deleting ID: {e}")
        return redirect('car:car_list_url')

    return redirect('car:car_list_url')


def update_car(request, slug):
    user = request.user

    if not (user.is_staff or hasattr(user, 'customer')):
        messages.error(request, "Access denied. Only customers, or admins can update car.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')
    context = {}

    obj = get_object_or_404(Car, slug=slug)

    form = CarRegistrationForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, f"The car '{form.instance.license_plate}' has been successfully updated.")
        return redirect('car:car_list_url')
    context['form'] = form
    print(form.errors)
    return render(request, 'car/update.html', context)


def check_plate_number(request):
    plate_number = request.GET.get("plate_number", "").upper().strip()
    exists = Car.objects.filter(plate_number=plate_number).exists()
    return JsonResponse({
        "exists": exists
    })


def activity_logs(request):
    logs = ActivityLog.objects.filter(user=request.user)[:20]
    return render(request, 'logs/activity.html', {'logs': logs})


def list_customer_cars(request, slug=None):
    user = request.user
    customer = None

    if user.is_staff or user.is_superuser:
        if slug:
            # Get the specific customer
            customer = get_object_or_404(Customer, slug=slug)
            car_qs = Car.objects.filter(customer=customer)
        else:
            car_qs = Car.objects.all()
    elif hasattr(user, 'customer'):
        # Normal user sees only their own cars
        customer = user.customer
        car_qs = Car.objects.filter(customer=customer)
    else:
        car_qs = Car.objects.none()

    car_qs = car_qs.order_by('-id')

    # Pagination
    paginator = Paginator(car_qs, 10)
    page_number = request.GET.get('page', 1)

    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    context = {
        'cars': page_obj,
    }
    if customer:
        context['customer'] = customer

    return render(request, 'car/all_customer_cars.html', context)
