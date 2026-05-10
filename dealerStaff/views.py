from django.conf import settings
from django.contrib import messages
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import EmailMessage
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from custom_user.models import CustomUser
from custom_user.views import custom_token_generator
from dealer.models import Dealer
from dealerStaff.forms import DealerStaffRegistrationForm
from dealerStaff.models import DealerStaff


def add_dealer_staff(request):
    dealer = Dealer.objects.get(user=request.user)

    if request.method == "POST":
        form = DealerStaffRegistrationForm(request.POST)
        if form.is_valid():
            try:

                user = CustomUser.objects.create_user(
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password1'],
                    is_staff_member=True
                )

                DealerStaff.objects.create(
                    user=user,
                    dealer=dealer,
                    full_name=form.cleaned_data['full_name'],
                    phone=form.cleaned_data['phone'],
                    city=form.cleaned_data['city'],
                    role=form.cleaned_data['role']
                )

                # Send email verification
                current_site = get_current_site(request)
                html_template = 'verification/activate_dealer_staff.html'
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

                messages.success(request, "Dealer Staff  account created. Please check your email to activate your "
                                          "account.")
                return redirect('custom_user:login_url')

            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")

        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")

    else:
        form = DealerStaffRegistrationForm()

    return render(request, "dealer/add_staff.html", {"form": form})
