from django.shortcuts import render, redirect


# Create your views here.
def dashboard(request):
    return redirect('custom_user:home_url')
