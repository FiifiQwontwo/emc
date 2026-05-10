from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import EmailMessage
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from custom_user.models import CustomUser
from custom_user.views import custom_token_generator
from service_provider.models import ServiceProvider
from serviceProviderStaff.models import ServiceProviderStaff
from serviceProviderStaff.forms import ServiceProviderStaffRegistrationForm


@login_required(login_url='custom_user:login_url')
def add_service_support(request):
    service_provider = ServiceProvider.objects.get(user=request.user)

    if request.method == "POST":
        form = ServiceProviderStaffRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = CustomUser.objects.create_user(
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password1'],
                    is_staff_member=True
                )

                ServiceProviderStaff.objects.create(
                    user=user,
                    service_provider=service_provider,
                    full_name=form.cleaned_data['full_name'],
                    phone=form.cleaned_data['phone'],
                    city=form.cleaned_data['city'],
                    role=form.cleaned_data['role']
                )

                # Send activation email
                current_site = get_current_site(request)
                html_template = 'verification/activate_service_staff.html'
                html_message = render_to_string(html_template, {
                    'user': user,
                    'domain': current_site.domain,
                    'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                    'token': custom_token_generator.make_token(user),
                })
                mail_subject = 'Activate Your Account'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [form.cleaned_data['email']]
                message = EmailMessage(mail_subject, html_message, email_from, recipient_list)
                message.content_subtype = "html"
                message.send()

                messages.success(request,
                                 "Service Staff account created. Please check your email to activate your account.")
                return redirect('custom_user:login_url')

            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")

    else:
        form = ServiceProviderStaffRegistrationForm()

    return render(request, "serviceprovider/add_staff.html", {"form": form})
