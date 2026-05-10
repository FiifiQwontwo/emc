from django.shortcuts import render, redirect
from .forms import SubscriptionForm
from .models import Subscription
from django.contrib import messages


# Create your views here.

def list_subscription(request):
    user = request.user
    if not user.is_authenticated:
        messages.error(request, 'You must be logged in to view subscriptions.')
        return redirect(request, 'subscriptions/list_subscription.html',
                      {'error': 'You must be logged in to view subscriptions.'})
