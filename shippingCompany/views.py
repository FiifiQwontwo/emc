from django.shortcuts import render


# Create your views here.
def shipping_dashboard(request):
    return render(request, 'shipping/dashboard.html')
