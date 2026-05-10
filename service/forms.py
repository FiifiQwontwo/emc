from django import forms
from car.models import Car
from customer.models import Customer
from service_provider.models import ServiceProvider
from .models import Service, ServiceOffering, Job, TowingDetail


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
        }


class ServiceOfferingForm(forms.ModelForm):
    service = forms.ModelChoiceField(label='service', queryset=Service.objects.all())
    provider = forms.ModelChoiceField(label='provider', queryset=ServiceProvider.objects.all())

    class Meta:
        model = ServiceOffering
        fields = ['service', 'provider', 'price']
        widgets = {
            'service': forms.Select(attrs={'class': 'form-control'}),
            'offering': forms.Select(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class JobForm(forms.ModelForm):
    service_offering = forms.ModelChoiceField(label='service offering', queryset=ServiceOffering.objects.all())
    customer = forms.ModelChoiceField(label='service offering', queryset=Customer.objects.all())
    car = forms.ModelChoiceField(label='service offering', queryset=Car.objects.all())
    assigned_provider = forms.ModelChoiceField(label='service offering', queryset=ServiceProvider.objects.all())

    class Meta:
        model = Job
        fields = ['status', 'appointment_date', 'service_offering', 'customer', 'car',
                  'completion_date',  'notes',  'assigned_provider']
        widgets = {

            'status': forms.Select(attrs={'class': 'form-control'}),

        }


class TowingDetailForm(forms.ModelForm):
    job = forms.ModelChoiceField(label='job', queryset=Job.objects.all())

    class Meta:
        model = TowingDetail
        fields = ['job', 'pickup_location', 'dropoff_location', 'distance_km', 'is_emergency', 'notes']
        widgets = {
            'pickup_location': forms.TextInput(attrs={'class': 'form-control'}),
            'dropoff_location': forms.TextInput(attrs={'class': 'form-control'}),
            'towing_date': forms.DateTimeInput(attrs={'class': 'form-control'}),
        }
