from django import forms


class SubscriptionForm(forms.Form):
    class Meta:
        fields = ['name', 'description', 'price', 'duration_in_months']
