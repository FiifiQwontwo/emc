from django import forms
from .models import Make


class MakeRegForm(forms.ModelForm):
    class Meta:
        model = Make
        fields = ['name', 'is_bus', 'logo', 'is_car', 'is_truck', 'is_motor', 'is_tractor']
