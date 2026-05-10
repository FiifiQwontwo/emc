from django import forms
from id.models import Identity_card
from .models import Registration


class RegistrationForm(forms.ModelForm):
    id_type = forms.ModelChoiceField(
        queryset=Identity_card.objects.all(),
        label='Identity Card Type',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Registration
        fields = ['legal_business_name', 'business_registration_certificate',
                  'name_of_owner', 'id_type', 'id_number', 'address', 'id_type_image',
                  'phone_number']

