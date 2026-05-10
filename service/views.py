import requests
from django.db import IntegrityError, transaction
from django.utils.http import urlencode
from django.contrib import messages
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from auditlog.helper import log_activity
from auditlog.models import ActivityLog
from custom_user.decorator import staff_required
from .forms import ServiceForm, JobForm, ServiceOfferingForm, TowingDetailForm
from .models import Service, Job, ServiceOffering
from car.models import Car
from customer.models import Customer
from service_provider.models import ServiceProvider
from django.db.models import Q
from django.utils.dateparse import parse_date
from decouple import config
from twilio.rest import Client

USER_SESSIONS = {}

TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = config('TWILIO_PHONE_NUMBER')
MNOTIFY_API_KEY = config('MNOTIFY_API_KEY')
MNOTIFY_SENDER_ID = "AutoMeka"

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


# Create your views here.
def send_mnotify_sms(phone, message):
    url = "https://api.mnotify.com/api/sms/quick"

    payload = {
        "recipient[]": [str(phone)],
        "message": message,
        "sender": MNOTIFY_SENDER_ID,
        "is_schedule": False,
        "schedule_date": ""
    }

    full_url = f"{url}?key={MNOTIFY_API_KEY}"

    try:
        response = requests.post(full_url, data=payload)
        print(f"RAW RESPONSE: {response.status_code} - {response.text}")

        response_data = response.json()
        if response_data.get("status") == "success":
            print(f"✅ SMS sent successfully to {phone}")
        else:
            print(f"❌ Failed to send SMS: {response_data.get('message')}")
    except Exception as e:
        print(f"❌ Error sending SMS: {e}")


@csrf_exempt
def send_whatsapp_message(phone, message):
    try:
        formatted_phone = f"whatsapp:{phone}"
        print(formatted_phone, TWILIO_PHONE_NUMBER)
        message = client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=formatted_phone
        )
        print(f"✅ WhatsApp message sent successfully: {message.sid}")

    except Exception as e:
        print(f"❌ Failed to send WhatsApp message: {e}")
        print("Attempting to send SMS instead...")
        send_mnotify_sms(phone, message)


# Create your views here.

def list_services(request):
    services = Service.objects.all()
    return render(request, 'service/list_services.html', {'services': services})


def service_offering_list(request):
    user = request.user

    # Base queryset
    if user.is_staff or user.is_superuser or hasattr(user, 'customer'):
        offering = ServiceOffering.objects.all()
    elif hasattr(user, 'serviceprovider'):
        offering = ServiceOffering.objects.filter(provider=user.serviceprovider)
    else:
        offering = ServiceOffering.objects.none()

    offering = offering.select_related('service', 'provider')

    #  Search
    search_query = request.GET.get('search', '')
    if search_query:
        offering = offering.filter(
            Q(service__name__icontains=search_query) |
            Q(provider__name__icontains=search_query)
        )

    #  Filter (status)
    status = request.GET.get('status')
    if status == 'active':
        offering = offering.filter(is_active=True)
    elif status == 'inactive':
        offering = offering.filter(is_active=False)

    offering = offering.order_by('-id')

    # Pagination
    paginator = Paginator(offering, 10)
    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'offerings': page_obj,
        'search_query': search_query,
        'status': status
    }

    return render(request, 'service/list_service_offerings.html', context)


def service_offering_add(request):
    user = request.user

    if not user.is_authenticated:
        messages.error(request, "You must be logged in to add a service offering.")
        return redirect('custom_user:login_url')

    if not (user.is_superuser or hasattr(user, 'serviceprovider')):
        messages.error(request, "Access denied. Only service providers or admins can add a service offering.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    try:
        provider = ServiceProvider.objects.get(user=user)
    except ServiceProvider.DoesNotExist:
        messages.error(request, 'You must be a service provider to add a service offering.')
        return redirect('custom_user:login_url')

    if request.method == 'POST':
        form = ServiceOfferingForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    service_offering = form.save(commit=False)
                    service_offering.provider = provider
                    service_offering.save()

                    transaction.on_commit(lambda: log_activity(
                        request=request,
                        action='create',
                        model_name='ServiceOffering',
                        object_id=str(service_offering.id),
                        description=f"Service offering '{service_offering}' created by {request.user.username}"
                    ))

                messages.success(request, 'Service offering added successfully.')
                return redirect('service:service_offering_list')

            except Exception as e:
                log_activity(
                    request=request,
                    action='create',
                    model_name='ServiceOffering',
                    description=f"Failed to create service offering. Error: {str(e)}"
                )
                messages.error(request, 'An error occurred while adding the service offering. Please try again.')

        else:
            log_activity(
                request=request,
                action='create',
                model_name='ServiceOffering',
                description=f"Failed to create service offering due to form errors: {form.errors.as_json()}"
            )
            messages.error(request, 'Invalid form submission. Please correct the errors and try again.')

    else:
        form = ServiceOfferingForm()

    return render(request, 'service/add_service_offering.html', {'form': form})


def job_list(request):
    user = request.user

    if user.is_staff or user.is_superuser:
        jobs = Job.objects.all()
    elif hasattr(user, 'customer'):
        jobs = Job.objects.filter(customer=user.customer)
    elif hasattr(user, 'serviceprovider'):
        jobs = Job.objects.filter(assigned_provider=user.serviceprovider)
    else:
        jobs = Job.objects.none()

    jobs = jobs.order_by('-id')

    paginator = Paginator(jobs, 10)
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    context = {'jobs': page_obj}
    return render(request, 'service/list_jobs.html', context)


def job_add(request):
    user = request.user

    if not user.is_authenticated:
        messages.error(request, "You must be logged in to request a service.")
        return redirect('custom_user:login_url')

    if not (user.is_superuser or hasattr(user, 'customer')):
        messages.error(request, "Access denied. Only customers or admins can request a service.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    try:
        customer = Customer.objects.get(user=user)
    except Customer.DoesNotExist:
        messages.error(request, 'You must be a customer to request a service.')
        return redirect('custom_user:login_url')

    if request.method == 'POST':
        form = JobForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    job = form.save(commit=False)
                    job.customer = customer
                    job.save()

                    transaction.on_commit(lambda: log_activity(
                        request=request,
                        action='create',
                        model_name='Job',
                        object_id=str(job.id),
                        description=f"Job '{job}' created by {request.user.username}"
                    ))
                    messages.success(request, 'Service requested successfully.')
                    return redirect('service:job_list')
            except Exception as e:
                log_activity(
                    request=request,
                    action='create',
                    model_name='Job',
                    description=f"Failed to create job. Error: {str(e)}"
                )
                messages.error(request, 'An error occurred while requesting the service. Please try again.')
        else:
            log_activity(
                request=request,
                action='create',
                model_name='Job',
                description=f"Failed to create job due to form errors: {form.errors.as_json()}"
            )
            messages.error(request, 'Invalid form submission. Please correct the errors and try again.')
    else:
        form = JobForm()
    return render(request, 'service/add_job.html', {'form': form})


@staff_required
def add_service(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            try:
                service_add = form.save(commit=False)
                service_add.save()
                messages.success(request, 'Service added successfully.')
                return redirect('service:list_services')
            except IntegrityError as e:
                messages.error(request, 'A service with this name already exists. Please choose a different name.')
        else:
            messages.error(request, 'An error occurred while adding the service. Please try again.')

    else:
        form = ServiceForm()
    context = {'form': form}
    return render(request, 'service/add_service.html', context)


def service_details(request, pk):
    try:
        service = Service.objects.get(pk=pk)
    except Service.DoesNotExist:
        messages.error(request, 'Service not found.')
        return redirect('service:list_services')

    return render(request, 'service/service_details.html', {'service': service})


def service_offering_details(request, pk):
    user = request.user

    if not (user.is_superuser or hasattr(user, 'customer')):
        messages.error(request, "Access denied. Only customers or admins can request a service.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    offering = ServiceOffering.objects.select_related('service', 'provider').get(pk=pk)
    activity_logs = ActivityLog.objects.filter(
        model_name="ServiceOffering",
        object_id=str(offering.id)
    ).order_by('-created_at')

    context = {
        'offering': offering,
        'activity_logs': activity_logs
    }

    return render(request, 'service/service_offering_details.html', {'offering': offering})


def towing_add(request, job_id):
    user = request.user

    if not user.is_authenticated:
        messages.error(request, "Login required.")
        return redirect('custom_user:login_url')

    if not (user.is_superuser or hasattr(user, 'serviceprovider')):
        messages.error(request, "Access denied.")
        return redirect('custom_user:login_url')

    job = get_object_or_404(Job, id=job_id)

    if job.job_type != 'towing':
        messages.error(request, "Only towing jobs allowed.")
        return redirect('service:job_list')

    if hasattr(job, 'towing_detail'):
        messages.error(request, "Already exists.")
        return redirect('service:job_list')

    if request.method == 'POST':
        form = TowingDetailForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    obj = form.save(commit=False)
                    obj.job = job
                    obj.save()

                    transaction.on_commit(lambda: log_activity(
                        request, "create", "TowingDetail",
                        f"Towing added for job {job.id}", str(obj.id)
                    ))

                messages.success(request, "Added successfully.")
                return redirect('service:job_list')

            except Exception as e:
                log_activity(request, "create", "TowingDetail", str(e))
                messages.error(request, "Error occurred.")

        else:
            log_activity(request, "create", "TowingDetail", str(form.errors))

    else:
        form = TowingDetailForm()

    return render(request, 'service/add_towing_detail.html', {
        'form': form,
        'job': job
    })
