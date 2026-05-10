from django import forms

from make.models import Make
from .models import Vehicle


class VehicleForm(forms.ModelForm):
    make = forms.ModelChoiceField(
        queryset=Make.objects.all(),
        empty_label="-- Select Vehicle Make --",
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        label="Vehicle Make"
    )

    class Meta:
        model = Vehicle
        fields = [
            'make',
            'model_name',
            'year',
            'transmission',
            'fuel_type',
            'body_style',
            'drive_type',
            'price_min',
            'price_max',
            'image',
            'is_active',
        ]

        widgets = {
            'model_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Vehicle Model (e.g., Corolla, Civic)',
            }),
            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1900,
                'max': 2100,
                'placeholder': 'Enter Year (e.g., 2022)',
            }),
            'transmission': forms.Select(attrs={
                'class': 'form-control',
            }),
            'fuel_type': forms.Select(attrs={
                'class': 'form-control',
            }),
            'body_style': forms.Select(attrs={
                'class': 'form-control',
            }),
            'drive_type': forms.Select(attrs={
                'class': 'form-control',
            }),
            'price_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Minimum Price (₵)',
            }),
            'price_max': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Maximum Price (₵)',
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

        labels = {
            'model_name': 'Model Name',
            'year': 'Year of Manufacture',
            'transmission': 'Transmission Type',
            'fuel_type': 'Fuel Type',
            'body_style': 'Body Style',
            'drive_type': 'Drive Type',
            'price_min': 'Minimum Price (₵)',
            'price_max': 'Maximum Price (₵)',
            'image': 'Vehicle Image',
            'is_active': 'Active Listing',
        }
