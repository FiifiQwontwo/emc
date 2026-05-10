from django.shortcuts import redirect
from django.http import HttpResponseForbidden


def user_has_attribute(attribute):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('customuser:login_url')
            if not getattr(request.user, attribute, False):
                return HttpResponseForbidden("You don't have permission to access this page.")
            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator


staff_required = user_has_attribute('is_staff')
customer_required = user_has_attribute('is_customer')
insurer_required = user_has_attribute('is_insurer')
dealer_required = user_has_attribute('is_dealer')
shipping_required = user_has_attribute('is_shippingCompany')
serviceprovider_required = user_has_attribute('is_serviceprovider')

