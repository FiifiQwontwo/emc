from django import forms

from id.models import Identity_card
from insurance.models import Insurance


class InsurerRegistration(forms.Form):
    email = forms.CharField(label='Email')
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput)
    first_name = forms.CharField(label='First Name', max_length=100)
    last_name = forms.CharField(label='Last Name', max_length=100)
    phone = forms.CharField(label='Phone Number', max_length=15)
    agent_code = forms.CharField(label='address')
    id_number = forms.CharField(label='id_number')
    id_type = forms.ModelChoiceField(queryset=Identity_card.objects.all(), label='ID Type')
    insurer = forms.ModelChoiceField(queryset=Insurance.objects.all(), label='Insurance Company')

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2