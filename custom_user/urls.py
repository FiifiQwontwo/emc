from .views import change_password, forgetPassword,companyRegistration, activate_company_account, dealerRegistrationView,activateShippingCompany_account, shippingRegistrationView,serviceProviderRegistrationView, customerRegistration, home, AdminRegistration, staffRegistration, unlock_account,activate_dealer_account, activate_serviceprovider_account,custom_login, resetPassword, validate_resetPassword, logout, activate_support_account,activate_admin_account, activate_customer_account, activate_insurer_account
from django.urls import path



app_name = 'custom_user'

urlpatterns = [
      path('', custom_login, name='login_url'),
      path('h/', home, name='home_url'),

      path('changepass/', change_password, name='change_password_url'),
      path('logout/', logout, name='logout_url'),
      path('unlock/', unlock_account, name='unlock_account_url'),
      path('fp/', forgetPassword, name='fpassword_url'),
      path('reset/', resetPassword, name='ressetpassword_url'),
      path('vpass/<uidb64>/<token>/', validate_resetPassword, name ='reset_password_validate_url'),

      path('activate_in/<uidb64>/<token>/', activate_insurer_account, name='activate_insurer_url'),
      path('activate_in/<uidb64>/<token>/', activate_insurer_account, name='activate_insurer_url'),
      path('activate_admin/<uidb64>/<token>/', activate_admin_account, name='activate_admin_url'),
      path('activate_support/<uidb64>/<token>/', activate_support_account, name='activate_support_url'),

      #customer
      path('signup/', customerRegistration, name='customer_registration_url'),
      path('activate_cust/<uidb64>/<token>/', activate_customer_account, name='activate_customer_url'),

      # dealer
      path('dls/', dealerRegistrationView, name='dealer_registration_url'),
      path('activate_dealer/<uidb64>/<token>/', activate_dealer_account, name='activate_dealer_url'),
      # Dealer staff
      # path('activate_dealer_staff/<uidb64>/<token>/', activate_dealerStaff_account, name='activate_dealerstaff_url'),
      # path('dealerstaff/', add_dealer_staff, name = 'dealer_staff_url'),

      #Admin
      path('sr/', staffRegistration, name='staff_registration_url'),
      path('sd/', AdminRegistration, name='admin_registration_url'),

      # Service Provider
     path('serviceprovider_signup/', serviceProviderRegistrationView, name='serviceprovider_registration_url'),
     path('activate_serviceprovider/<uidb64>/<token>/', activate_serviceprovider_account, name='activate_serviceprovider_url'),

    # Service Provider Staff
   # path('serviceproviderstaff/', add_service_support, name='service_provider_staff_url'),
    # path('activate_serviceproviderstaff/<uidb64>/<token>/', activate_serviceProviderStaff, name='activate_serviceproviderstaff_url'),

    # Shipping Company
    path('shipping_signup/', shippingRegistrationView, name='shipping_registration_url'),
    path('activate_shipping/<uidb64>/<token>/', activateShippingCompany_account, name='activate_shipping_url'),

    # Company as Customer
    path('activate_comp/<uidb64>/<token>/', activate_company_account, name='activate_company_url'),
    path('add_comp/', companyRegistration, name='add_company_url'),











    ]