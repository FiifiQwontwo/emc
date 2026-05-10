from django import forms
from .models import TermsAndConditions


class TermsAndConditionsForm(forms.ModelForm):
    class Meta:
        model = TermsAndConditions
        fields = ('title', 'pdf_file')
