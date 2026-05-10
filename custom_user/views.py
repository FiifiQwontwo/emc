from datetime import timedelta, datetime
from django.conf import settings
from django.contrib import auth, messages
from django.contrib.auth import login, get_user_model, update_session_auth_hash, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import EmailMessage
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.csrf import csrf_exempt

from car.models import Car
from .utils import get_dashboard_redirect
from company.models import Company
from custom_user.helper import AccountLockHelper
from custom_user.models import UserAgentInfo, CustomUser, Staff, Admin
from user_agents import parse
from shippingCompany.forms import ShippingCompanyRegistration
from shippingCompany.models import ShippingCompany
from service_provider.forms import ServiceProviderRegistration
from service_provider.models import ServiceProvider
from .forms import AdminStaffForm, StaffForm, UserLoginForm
from customer.forms import CustomerRegistration
from customer.models import Customer
from dealer.forms import DealerRegistration
from dealer.models import Dealer
from company.forms import CompanyRegistration

lock_helper = AccountLockHelper(timeout_hours=12)


def extract_device_info(user_agent_str):
    user_agent = parse(user_agent_str)

    device_types = (
        'Mobile' if user_agent.is_mobile else
        'Tablet' if user_agent.is_tablet else
        'PC' if user_agent.is_pc else
        'Bot' if user_agent.is_bot else
        'Other'
    )
    operating_system = user_agent.os.family
    browser = user_agent.browser.family

    return device_types, operating_system, browser


def capture_device_info(request, user):
    ip_address = request.META.get('REMOTE_ADDR', '')
    user_agent_str = request.META.get('HTTP_USER_AGENT', '')
    device_type, operating_system, browser = extract_device_info(user_agent_str)

    UserAgentInfo.objects.create(
        user=user,
        ip_address=ip_address,
        user_agent=user_agent_str,
        device_type=device_type,
        operating_system=operating_system,
        browser=browser,
        created_at=timezone.now()
    )


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    return ip


def unlock_account(request):
    token = request.GET.get("token")
    email = lock_helper.verify_and_unlock(token)
    if not email:
        return HttpResponse("Invalid or expired unlock link.", status=400)
    return HttpResponse("Your account has been unlocked. You can now log in.")


def logout(request):
    auth.logout(request)
    messages.success(request, "You have successfully logged out.")
    return redirect('custom_user:login_url')


class CustomTokenGenerator(PasswordResetTokenGenerator):
    INTERVAL = 20
    BASE_TIME = 978307200

    def check_token(self, user, token):
        if not super().check_token(user, token):
            return False

        try:
            ts_b36 = token.split("-")[0]
            ts_int = int(ts_b36, 36)
        except Exception:
            return False

        unix_ts = (ts_int * self.INTERVAL) + self.BASE_TIME

        token_time = datetime.fromtimestamp(unix_ts, tz=timezone.utc)
        token_lifetime = timedelta(hours=24)

        if timezone.now() - token_time > token_lifetime:
            return False

        return True


custom_token_generator = CustomTokenGenerator()


def activate_account(
    request,
    uidb64,
    token,
    success_message,
    success_redirect_url,
    error_message,
    error_redirect_url
):

    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        User = get_user_model()
        user = User._default_manager.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and custom_token_generator.check_token(user, token):

        if user.is_active:
            messages.info(request, "Your account is already activated.")
            return redirect(success_redirect_url)

        user.is_active = True
        user.save(update_fields=['is_active'])

        login(request, user)

        messages.success(request, success_message)
        return redirect(success_redirect_url)

    else:
        messages.error(request, error_message)
        return redirect(error_redirect_url)


def activate_dealer_account(request, uidb64, token):
    success_url = reverse('registration:register_url')
    error_url = reverse('custom_user:dealer_registration_url')

    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your dealer account has been activated successfully! Please complete your business "
                        "registration.",
        success_redirect_url=success_url,
        error_message="The activation link is invalid or has expired.",
        error_redirect_url=error_url
    )


#
# def activate_dealerStaff_account(request, uidb64, token):
#     success_url = reverse('custom_user:home_url')
#
#     return activate_account(
#         request,
#         uidb64,
#         token,
#         success_message="Your staff  account has been activated successfully! Please complete your business "
#                         "registration.",
#         success_redirect_url=success_url,
#         error_message="The activation link is invalid or has expired.",
#         error_redirect_url=success_url
#     )


def activate_company_account(request, uidb64, token):
    success_url = reverse('company:company_dashboard_url')
    error_url = reverse('custom_user:add_company_url')

    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your   account has been activated successfully! Please complete your business "
                        "registration.",
        success_redirect_url=success_url,
        error_message="The activation link is invalid or has expired.",
        error_redirect_url=error_url
    )


def activate_serviceProviderStaff(request, uidb64, token):
    success_url = reverse('custom_user:home_url')
    error_url = reverse('custom_user:home_url')

    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your staff  account has been activated successfully! Please complete your business "
                        "registration.",
        success_redirect_url=success_url,
        error_message="The activation link is invalid or has expired.",
        error_redirect_url=success_url
    )


def activateShippingCompany_account(request, uidb64, token):
    success_url = reverse('registration:register_url')
    error_url = reverse('custom_user:shipping_registration_url')

    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your account has been activated successfully! Please complete your business registration.",
        success_redirect_url=success_url,
        error_message="The activation link is invalid or has expired.",
        error_redirect_url=error_url
    )


def activate_serviceprovider_account(request, uidb64, token):
    success_url = reverse('registration:register_url')
    error_url = reverse('custom_user:serviceprovider_registration_url')

    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your service provider account has been activated. You can now log in.",
        success_redirect_url=success_url,
        error_message="Activation link is invalid or has expired.",
        error_redirect_url=error_url
    )


def activate_insurer_account(request, uidb64, token):
    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your insurer account has been activated. You can now log in.",
        success_redirect_url='custom_user:login_url',
        error_message="Activation link is invalid or has expired.",
        error_redirect_url='login_url'
    )


def get_user_agents(request):
    return request.META.get('HTTP_USER_AGENT', '')


def activate_customer_account(request, uidb64, token):
    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your customer account has been activated. You can now log in.",
        success_redirect_url='custom_user:login_url',
        error_message="Activation link is invalid or has expired.",
        error_redirect_url='custom_user:customer_registration_url'
    )


def activate_admin_account(request, uidb64, token):
    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your admin account has been activated. You can now log in.",
        success_redirect_url='custom_user:login_url',
        error_message="Activation link is invalid or has expired.",
        error_redirect_url='custom:admin_registration_url'
    )


def activate_support_account(request, uidb64, token):
    return activate_account(
        request,
        uidb64,
        token,
        success_message="Your support staff account has been activated. You can now log in.",
        success_redirect_url='custom_user:login_url',
        error_message="Activation link is invalid or has expired.",
        error_redirect_url='custom_user:staff_registration_url'
    )


@csrf_exempt
def custom_login(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if lock_helper.is_locked(email):
            messages.error(
                request,
                "Your account is locked. Please check your email for an unlock link."
            )
            return render(request, 'accounts/login.html')

        user = authenticate(request, email=email, password=password)

        if user and user.is_active:
            try:
                with transaction.atomic():
                    login(request, user)

                    user_agent = request.META.get('HTTP_USER_AGENT', '')
                    ip_address = request.META.get('REMOTE_ADDR', '')

                    UserAgentInfo.objects.create(
                        user=user,
                        ip_address=ip_address,
                        user_agent=user_agent,
                        created_at=timezone.now()
                    )
                    lock_helper.clear_attempts(email)

                    request.session['is_mobile'] = 'Mobile' in user_agent

                messages.success(request, "You have successfully logged in.")
                return redirect(get_dashboard_redirect(user))

            except Exception as e:
                # Atomic rollback happens automatically
                messages.error(
                    request,
                    "Login failed due to a system error. Please try again."
                )
                return render(request, 'accounts/login.html')

        #  Inactive account
        if user and not user.is_active:
            messages.error(
                request,
                "Your account is inactive. Please check your email."
            )
            return render(request, 'accounts/login.html')

        locked, attempts = lock_helper.record_failed_attempt(email)

        if locked:
            user_obj = CustomUser.objects.filter(email=email).first()
            if user_obj:
                lock_helper.send_unlock_email(user_obj, request)

            messages.error(
                request,
                "Your account is locked. We've sent you an unlock email."
            )
        else:
            messages.error(
                request,
                f"Invalid email or password. Attempt {attempts}/5."
            )

    return render(request, 'accounts/login.html')


def forgetPassword(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()

        if not email:
            messages.error(request, "Please enter your email address.")
            return redirect('custom_user:forget_password')

        user = None

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            pass

        if user:
            current_site = get_current_site(request)

            mail_subject = 'Reset Your Password'
            message = render_to_string('verification/reset_verification.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': custom_token_generator.make_token(user),
            })

            email_message = EmailMessage(
                mail_subject,
                message,
                to=[email]
            )
            email_message.content_subtype = "html"
            email_message.send()

        messages.success(
            request,
            "If an account with that email exists, a password reset link has been sent."
        )

        return redirect('custom_user:login_url')

    return render(request, 'accounts/forget_password.html')


def validate_resetPassword(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        User = get_user_model()
        user = User._default_manager.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and custom_token_generator.check_token(user, token):
        request.session['reset_user_id'] = user.pk
        messages.success(request, "Please set your new password.")
        return redirect('custom_user:ressetpassword_url')
    else:
        messages.error(request, "The reset link is invalid or has expired.")
        return redirect('custom_user:forgetPassword')


def resetPassword(request):
    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('custom_user:ressetpassword_url')

        uid = request.session.get('reset_user_id')

        if not uid:
            messages.error(request, "Session expired. Please initiate the reset process again.")
            return redirect('custom_user:fpassword_url')

        try:
            user = CustomUser.objects.get(pk=uid)
        except CustomUser.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('custom_user:fpassword_url')

        user.set_password(password)
        user.save()

        # Remove session key to prevent reuse
        request.session.pop('reset_user_id', None)

        messages.success(request, "Your password has been reset successfully. You can now log in.")
        return redirect('custom_user:login_url')

    return render(request, 'accounts/reset_password.html')


@login_required
def change_password(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        user = request.user

        if new_password == confirm_password:
            if user.check_password(current_password):
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password Update successfully.")
                return redirect('index_url')
            else:
                messages.error(request, "Current password is incorrect.")
                return redirect('change_password_url')
        else:
            messages.error(request, "New passwords do not match.")
            return redirect('change_password_url')

    if hasattr(request.user, 'dealer'):
        template_name = 'dealer/change_password.html'
    elif hasattr(request.user, 'serviceprovider'):
        template_name = 'serviceprovider/change_password.html'
    elif hasattr(request.user, 'insurer'):
        template_name = 'insurer/change_password.html'
    elif hasattr(request.user, 'customer'):
        template_name = 'customer/change_password.html'
    else:
        template_name = 'accounts/change_password.html'

    return render(request, template_name)


def staffRegistration(request):
    if request.method == 'POST':
        form = StaffForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password1']

            try:
                with transaction.atomic():

                    user = CustomUser.objects.create_user(
                        email=email,
                        password=password,
                        is_staff=True
                    )

                    ip = request.META.get('HTTP_X_FORWARDED_FOR')
                    ip = ip.split(',')[0] if ip else request.META.get('REMOTE_ADDR', '')
                    user_agent = request.META.get('HTTP_USER_AGENT', '')

                    Staff.objects.create(
                        user=user,
                        full_name=form.cleaned_data['full_name'],
                        last_updated_ip=ip,
                        last_user_agent=user_agent,
                        last_update=timezone.now()
                    )

                current_site = get_current_site(request)
                html_message = render_to_string(
                    'verification/activate_support_email.html',
                    {
                        'user': user,
                        'domain': current_site.domain,
                        'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                        'token': custom_token_generator.make_token(user),
                    }
                )

                message = EmailMessage(
                    subject='Activate Your Support Staff Account',
                    body=html_message,
                    from_email=settings.EMAIL_HOST_USER,
                    to=[email],
                )
                message.content_subtype = "html"
                message.send(fail_silently=False)

                messages.success(
                    request,
                    "Support staff account created. Please check your email to activate your account."
                )
                return redirect('custom_user:login_url')

            except Exception:
                messages.error(
                    request,
                    "An unexpected error occurred while creating the account. Please try again."
                )

        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.replace('_', ' ').capitalize()}: {error}")

    else:
        form = StaffForm()

    return render(
        request,
        'accounts/support_staff_registration.html',
        {'form': form}
    )


def home(request):
    if request.user.is_authenticated:
        try:
            customer = Customer.objects.get(user=request.user)
            total_cars = Car.objects.filter(customer=customer).count()

        except Customer.DoesNotExist:
            total_cars = 0
    else:
        total_cars = 0

    context = {'total_cars': total_cars}
    print(total_cars)
    return render(request, 'index.html', context)


def AdminRegistration(request):
    if request.method == 'POST':
        form = AdminStaffForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password1']

            try:
                with transaction.atomic():
                    user = CustomUser.objects.create_user(
                        email=email,
                        password=password,
                        is_staff=True,
                        is_superuser=True
                    )
                    ip = request.META.get('HTTP_X_FORWARDED_FOR')
                    if ip:
                        ip = ip.split(",")[0]
                    else:
                        ip = request.META.get('REMOTE_ADDR')
                        user_agent = request.META.get('HTTP_USER_AGENT', '')

                    Admin.objects.create(
                        user=user,
                        full_name=form.cleaned_data['full_name'],
                        last_updated_ip=ip,
                        last_user_agent=user_agent,
                        last_update=timezone.now()

                    )

                current_site = get_current_site(request)
                html_template = 'verification/activate_admin_email.html'
                html_message = render_to_string(html_template, {
                    'user': user,
                    'domain': current_site.domain,
                    'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                    'token': custom_token_generator.make_token(user),
                })
                mail_subject = 'Activate Your Admin  Account'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [email]
                message = EmailMessage(
                    mail_subject, html_message, email_from, recipient_list
                )
                message.content_subtype = "html"
                message.send()
                messages.success(request, "Admin account created. Please check your email to activate your "
                                          "account.")
                return redirect('custom_user:login_url')
            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    else:
        form = AdminStaffForm()
    return render(request, 'accounts/admin_registration.html', {'form': form})


def customerRegistration(request):
    if request.method == 'POST':
        form = CustomerRegistration(request.POST)
        if form.is_valid():
            try:
                email = form.cleaned_data['email']
                password = form.cleaned_data['password1']
                user = CustomUser.objects.create_user(email=email, password=password, is_customer=True)

                user_agent = request.META.get('HTTP_USER_AGENT', '')
                Customer.objects.create(
                    user=user,
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    phone_number=form.cleaned_data['phone_number']
                )
                current_site = get_current_site(request)
                html_template = 'verification/activate_customer_email.html'
                html_message = render_to_string(html_template, {
                    'user': user,
                    'domain': current_site.domain,
                    'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                    'token': custom_token_generator.make_token(user),
                })
                mail_subject = 'Activate Your  Account'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [email]
                message = EmailMessage(
                    mail_subject, html_message, email_from, recipient_list
                )
                message.content_subtype = "html"
                message.send()
                messages.success(request, "Customer account created. Please check your email to activate your "
                                          "account.")
                return redirect('custom_user:login_url')
            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    else:
        form = StaffForm()
    return render(request, 'customer/registration.html', {'form': form})


def dealerRegistrationView(request):
    if request.method == 'POST':
        form = DealerRegistration(request.POST)
        if form.is_valid():
            try:
                email = form.cleaned_data['email']
                password = form.cleaned_data['password1']
                user = CustomUser.objects.create_user(email=email, password=password, is_dealer=True,  is_active=False)

                user_agent = request.META.get('HTTP_USER_AGENT', '')
                dealer = Dealer.objects.create(
                    user=user,
                    business_name=form.cleaned_data['business_name'],
                    city=form.cleaned_data['city']


                )

                current_site = get_current_site(request)
                html_template = 'verification/activate_dealer_email.html'
                html_message = render_to_string(html_template, {
                    'user': user,
                    'domain': current_site.domain,
                    'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                    'token': custom_token_generator.make_token(user),
                })
                mail_subject = 'Activate Your  Account'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [email]
                message = EmailMessage(
                    mail_subject, html_message, email_from, recipient_list
                )
                message.content_subtype = "html"
                message.send()
                messages.success(request, "Dealer account created. Please check your email to activate your "
                                          "account.")
                return redirect('custom_user:login_url')
            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    else:
        form = DealerRegistration()
    return render(request, 'dealer/registration.html', {'form': form})


def serviceProviderRegistrationView(request):
    if request.method == 'POST':
        form = ServiceProviderRegistration(request.POST)
        if form.is_valid():
            try:
                email = form.cleaned_data['email']
                password = form.cleaned_data['password1']
                user = CustomUser.objects.create_user(email=email, password=password, is_serviceprovider=True,  is_active=False)

                user_agent = request.META.get('HTTP_USER_AGENT', '')
                service_provider = ServiceProvider.objects.create(
                    user=user,
                    name=form.cleaned_data['name']


                )

                current_site = get_current_site(request)
                html_template = 'verification/activate_provider_email.html'
                html_message = render_to_string(html_template, {
                    'user': user,
                    'domain': current_site.domain,
                    'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                    'token': custom_token_generator.make_token(user),
                })
                mail_subject = 'Activate Your  Account'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [email]
                message = EmailMessage(
                    mail_subject, html_message, email_from, recipient_list
                )
                message.content_subtype = "html"
                message.send()
                messages.success(request, "Service Provider account created. Please check your email to activate your "
                                          "account.")
                return redirect('custom_user:login_url')
            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    else:
        form = ServiceProviderRegistration()
    return render(request, 'serviceprovider/registration.html', {'form': form})


def shippingRegistrationView(request):
    if request.method == 'POST':
        form = ShippingCompanyRegistration(request.POST)
        if form.is_valid():
            try:
                email = form.cleaned_data['email']
                password = form.cleaned_data['password1']
                user = CustomUser.objects.create_user(email=email, password=password, is_shippingCompany=True)

                user_agent = request.META.get('HTTP_USER_AGENT', '')
                ShippingCompany.objects.create(
                    user=user,
                    name=form.cleaned_data['name'],
                    logo=form.cleaned_data['logo'],
                    city=form.cleaned_data['city'],
                    phone=form.cleaned_data['phone'],
                    address=form.cleaned_data['address']

                )

                current_site = get_current_site(request)
                html_template = 'verification/shipping_verification.html'
                html_message = render_to_string(html_template, {
                    'user': user,
                    'domain': current_site.domain,
                    'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                    'token': custom_token_generator.make_token(user),
                })
                mail_subject = 'Activate Your  Account'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [email]
                message = EmailMessage(
                    mail_subject, html_message, email_from, recipient_list
                )
                message.content_subtype = "html"
                message.send()
                messages.success(request, "Shipping Company account created. Please check your email to activate your "
                                          "account.")
                return redirect('registration:register_url  ')
            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    else:
        form = ShippingCompanyRegistration()
    return render(request, 'shipping/registration.html', {'form': form})


def companyRegistration(request):
    if request.method == 'POST':
        form = CompanyRegistration(request.POST)
        if form.is_valid():
            try:
                email = form.cleaned_data['email']
                password = form.cleaned_data['password1']
                user = CustomUser.objects.create_user(email=email, password=password, is_company=True)
                ip = request.META.get('HTTP_X_FORWARDED_FOR')
                if ip:
                    ip = ip.split(",")[0]
                else:
                    ip = request.META.get('REMOTE_ADDR')
                user_agent = request.META.get('HTTP_USER_AGENT', '')
                Company.objects.create(
                    user=user,
                    name=form.cleaned_data['name'],
                    city=form.cleaned_data['city'],
                    phone=form.cleaned_data['phone'],
                    logo=form.cleaned_data['logo'],
                )

                current_site = get_current_site(request)
                html_template = 'verification/activate_company.html'
                html_message = render_to_string(html_template, {
                    'user': user,
                    'domain': current_site.domain,
                    'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                    'token': custom_token_generator.make_token(user),
                })
                mail_subject = 'Activate Your  Account'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [email]
                message = EmailMessage(
                    mail_subject, html_message, email_from, recipient_list
                )
                message.content_subtype = "html"
                message.send()
                messages.success(request, "account created. Please check your email to activate your "
                                          "account.")
                return redirect('custom_user:login_url')
            except Exception as e:
                messages.error(request, f"An error occurred: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    else:
        form = CompanyRegistration()
    return render(request, 'accounts/company_registration.html', {'form': form})
