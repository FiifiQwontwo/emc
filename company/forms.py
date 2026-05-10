from django import forms

from city.models import City


class CompanyRegistration(forms.Form):
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={
        'placeholder': 'Enter email address',
        'class': 'form-control'
    }))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'placeholder': 'Enter password',
        'class': 'form-control'
    }))
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={
        'placeholder': 'Confirm password',
        'class': 'form-control'
    }))
    name = forms.CharField(label='Business Name', max_length=100, widget=forms.TextInput(attrs={
        'placeholder': 'Enter business name',
        'class': 'form-control'
    }))
    city = forms.ModelChoiceField(
        queryset=City.objects.all(),
        label='City',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(label='Phone Number', max_length=15, widget=forms.TextInput(attrs={
        'placeholder': 'Enter phone number',
        'class': 'form-control'
    }))

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2
