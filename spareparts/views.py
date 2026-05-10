from django.core.paginator import PageNotAnInteger, EmptyPage, Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.urls import reverse
from django.utils.http import urlencode
from dealer.models import Dealer
from .models import SparePart
from .forms import SparePartForm


# Create your views here.

def add_spare_part(request):

    if not (request.user.is_superuser or request.user.is_dealer):
        messages.error(request, "Access denied. Only dealers or admins can add spare parts.")
        return redirect('custom_user:home_url')

    dealer = None

    if request.user.is_dealer:
        try:
            dealer = Dealer.objects.get(user=request.user)
        except Dealer.DoesNotExist:
            messages.error(request, "Dealer profile not found.")
            return redirect('custom_user:home_url')

    if request.method == "POST":
        form = SparePartForm(request.POST, request.FILES)

        if form.is_valid():
            spare_part = form.save(commit=False)

            if dealer:
                spare_part.dealer = dealer

            spare_part.save()
            form.save_m2m()

            messages.success(request, "Spare part added successfully.")
            return redirect("spareparts:dealer_spare_parts_url")

        else:
            messages.error(request, "Please correct the errors below.")

    else:
        form = SparePartForm()

    return render(request, "spare_parts/add.html", {"form": form})


@login_required
def dealer_spare_parts(request):
    dealer = request.user.dealer
    spare_parts = SparePart.objects.filter(dealer=dealer, is_active=True)

    return render(request, 'spare_parts/dealer/spare_part_list.html', {
        'spare_parts': spare_parts
    })


def spare_part_detail(request, slug):
    spare_part = get_object_or_404(
        SparePart,
        slug=slug,
        is_active=True
    )

    return render(request, 'spare_parts/customer/spare_part_detail.html', {
        'spare_part': spare_part
    })


# @login_required
# @transaction.atomic
# def create_spare_part_order(request, slug):
#     spare_part = get_object_or_404(SparePart, slug=slug, is_active=True)
#     customer = request.user.customer
#
#     if request.method == "POST":
#         form = SparePartOrderForm(request.POST)
#         if form.is_valid():
#             quantity = form.cleaned_data['quantity']
#
#             if quantity > spare_part.stock_quantity:
#                 messages.error(request, "Not enough stock available.")
#                 return redirect('spare_part_detail', slug=slug)
#
#             order = form.save(commit=False)
#             order.customer = customer
#             order.spare_part = spare_part
#             order.unit_cost = spare_part.unit_price
#             order.total_cost = quantity * spare_part.unit_price
#
#             # Deduct stock
#             spare_part.stock_quantity -= quantity
#             spare_part.save()
#
#             order.save()
#
#             messages.success(request, "Order placed successfully.")
#             return redirect('customer_orders')
#     else:
#         form = SparePartOrderForm()
#
#     return render(request, 'spare_parts/customer/create_order.html', {
#         'form': form,
#         'spare_part': spare_part
#     })


@login_required
def dealer_orders(request):
    dealer = request.user.dealer

    orders = SparePartOrder.objects.filter(
        spare_part__dealer=dealer
    ).select_related('customer', 'spare_part')

    return render(request, 'spare_parts/dealer/order_list.html', {
        'orders': orders
    })


@login_required
def customer_orders(request):
    customer = request.user.customer

    orders = SparePartOrder.objects.filter(
        customer=customer
    ).select_related('spare_part')

    return render(request, 'spare_parts/customer/order_list.html', {
        'orders': orders
    })


@login_required
def list_spareParts(request):
    user = request.user

    if user.is_staff or request.user.is_superuser or user.is_customer:
        list_parts= SparePart.objects.all()
    elif hasattr(user,'dealer'):
        list_parts = SparePart.objects.filter(dealer=user.dealer)
    else:
        list_parts = SparePart.objects.none()

    list_parts = list_parts.order_by('-id')

    paginator = Paginator(list_parts, 20)
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    context = {
        'list_parts': page_obj
    }
    return render(request, 'spare_parts/list_parts.html', context)
