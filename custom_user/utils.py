
def get_dashboard_redirect(user):
    if user.is_superuser or user.is_staff:
        return 'custom_user:home_url'

    if user.is_company:
        return 'company:company_dashboard_url'
    if user.is_dealer:
        return 'dealer:dealer_dashboard_url'
    if user.is_shippingCompany:
        return 'shippingCompany:shipping_dashboard_url'
    if user.is_serviceprovider:
        return 'service_provider:service_provider_dashboard_url'
    if user.is_insurer:
        return 'dashboard:insurer'

    if user.customer:
        return 'customer:customer_dashboard_url'

    return 'custom_user:home_url'
