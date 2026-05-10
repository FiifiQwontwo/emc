from django import forms
from .models import Identity_card


class IdentityForm(forms.ModelForm):
    class Meta:
        model = Identity_card
        fields = 'name', 'pic'
