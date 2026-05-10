from django import forms
from city.models import City
from .models import ShippingStaff


class ShippingStaffRegistrationForm(forms.Form):
    email = forms.EmailField(
        label='Staff Email',
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter staff email address',
            'class': 'form-control'
        })
    )

    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password',
            'class': 'form-control'
        })
    )

    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm password',
            'class': 'form-control'
        })
    )

    full_name = forms.CharField(
        label='Full Name',
        max_length=120,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter full name',
            'class': 'form-control'
        })
    )

    phone = forms.CharField(
        label='Phone Number',
        max_length=15,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter phone number',
            'class': 'form-control'
        })
    )

    role = forms.ChoiceField(
        label='Role',
        choices=[
            ("loader", "Loader"),
            ("driver", "Driver"),
            ('dispatch', 'Dispatch Officer'),
            ("manager", "Manager"),
            ("support", "Customer Support"),
            ("sales", "Sales Staff")
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    city = forms.ModelChoiceField(
        queryset=City.objects.all(),
        label='City',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    is_active = forms.BooleanField(
        label='Is Active',
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match.")
        return password2

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if ShippingStaff.objects.filter(user__email=email).exists():
            raise forms.ValidationError("A staff account already exists with this email.")

        return email
