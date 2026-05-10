from django import forms
from .models import Insurance


class InsuranceForm(forms.ModelForm):
    class Meta:
        model = Insurance
        fields = ('name', 'phone', 'logo',
                  'location', 'api_endpoint')
