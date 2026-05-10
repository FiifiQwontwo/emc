from django.contrib import messages
from django.shortcuts import render, redirect
from id.models import Identity_card
from .forms import RegistrationForm
from notification.utilis import create_notification
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Registration

User = get_user_model()


# Create your views here.

def registerView(request):
    user = request.user

    if not (user.is_dealer or user.is_serviceprovider or user.is_superuser):
        messages.error(request, "Only dealers or service providers can register.")
        return redirect('custom_user:home_url')

    if Registration.objects.filter(user=user).exists():
        messages.info(request, "You’ve already registered your business.")
        return redirect('custom_user:home_url')

    identity_cards = Identity_card.objects.all()

    if request.method == 'POST':
        form = RegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            registration = form.save(commit=False)
            registration.user = user
            registration.save()

            admins = User.objects.filter(is_staff=True).only("id", "email")

            for admin in admins:
                create_notification(
                    user=admin,
                    message=f"{user.email} just submitted a registration request",
                    notification_type="registration",
                    url=reverse('registration:list_register_url')
                )

            if user.is_dealer:
                messages.success(request, "Dealer registration completed successfully.")
                return redirect('custom_user:home_url')
            elif user.is_serviceprovider:
                messages.success(request, "Service provider registration completed successfully.")
                return redirect('custom_user:home_url')

        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegistrationForm()
        context = {
            'form': form,
            'identity_cards': identity_cards,
        }

        return render(request, 'registration/register.html', context)


def ListRegistrationsView(request):
    user = request.user

    if not user.is_staff:
        messages.error(request, "Only admins can view registrations.")
        return redirect('custom_user:home_url')

    registrations = Registration.objects.all().select_related('user').only(
        'id', 'user__email', 'business_name', 'business_registration_number',
        'identity_card_type', 'identity_card_number', 'identity_card_image',
        'created_at'
    )

    context = {
        'registrations': registrations
    }

    return render(request, 'registration/list_registrations.html', context)
