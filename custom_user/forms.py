from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class UserLoginForm(forms.Form):
    username = forms.CharField(max_length=100, label='Email')
    password = forms.CharField(widget=forms.PasswordInput)


class StaffForm(forms.Form):
    email = forms.EmailField(label='Email')
    password1 = forms.CharField(widget=forms.PasswordInput, label='Password')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')
    full_name = forms.CharField(label='full_name', max_length=255)

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2


class AdminStaffForm(forms.Form):
    email = forms.EmailField(label='Email')
    password1 = forms.CharField(widget=forms.PasswordInput, label='Password')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')
    full_name = forms.CharField(label='full_name', max_length=255)

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2
