from django import forms
from .models import Car, CarImage
from customer.models import Customer
from makemodel.models import Vehicle


class CarRegistrationForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = [
            'model',
            'fueltype',
            'license_plate',
            'condition',
            'color',
            'model_year',
            'vin',
            'engine_size',
        ]
        widgets = {
            'fueltype': forms.Select(attrs={
                'class': 'form-select am-select',
            }),
            'condition': forms.Select(attrs={
                'class': 'form-select am-select',
            }),
        }

    model = forms.ModelChoiceField(label='model', queryset=Vehicle.objects.all())


class CarImageRegistrationForm(forms.ModelForm):
    class Meta:
        model = CarImage
        fields = ('car', 'image', 'caption')

    car = forms.ModelChoiceField(label='car', queryset=Car.objects.all())
