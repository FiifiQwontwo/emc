from urllib.parse import urlencode
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .forms import IdentityForm
from .models import Identity_card


def ListIDs(request):
    dis = Identity_card.objects.all().order_by('id')
    clipage = Paginator(dis, 10)
    page_num = request.GET.get('page', 1)
    try:
        page = clipage.page(page_num)
    except EmptyPage:
        page = clipage.page(1)

    context = {
        'dis': page
    }
    return render(request, 'ids/list.html', context)


# Create your views here.
def id_add(request):
    user = request.user

    if not user.is_authenticated:
        messages.error(request, "You must be logged in to add an ID.")
        return redirect('custom_user:login_url')

    if not (user.is_superuser or hasattr(user, 'staff')):
        messages.error(request, "Access denied. Only  admins can add an ID.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    if request.method == 'POST':
        form = IdentityForm(request.POST, request.FILES)
        if form.is_valid():
            id_card = form.save(commit=False)
            id_card.created_by = request.user
            id_card.save()

            messages.success(
                request,
                f"The Id  has been successfully added."
            )
            return redirect('id:list_ids_url')
        else:
            messages.error(request, 'Invalid form data. Please check the fields.')

    else:
        form = IdentityForm()

    return render(request, 'ids/add.html', {'form': form})


def update_id(request, pk):
    user = request.user

    if not user.is_superuser:
        messages.error(request, "Access denied. Only admins can update IDs.")
        next_url = request.get_full_path()
        login_url = reverse('customuser:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    obj = get_object_or_404(Identity_card, pk=pk)

    if request.method == 'POST':
        form = IdentityForm(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, "ID card updated successfully.")
            return redirect('id:list_ids_url')
        else:
            messages.error(request, "There was an error updating the ID card. Please correct the errors below.")
    else:
        form = IdentityForm(instance=obj)

    return render(request, 'ids/update.html', {'form': form, 'identity_card': obj})


def delete_id(request, pk):
    user = request.user

    if not user.is_superuser:
        messages.error(request, "Access denied. Only admins can delete IDs.")
        next_url = request.get_full_path()
        login_url = reverse('customuser:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    ins = get_object_or_404(Identity_card, pk=pk)

    if request.method == 'POST':
        try:
            ins.delete()
            messages.success(request, f"The ID card '{ins}' has been successfully deleted.")
        except Exception as e:
            messages.error(request, f"Error deleting ID: {e}")
        return redirect('id:list_ids_url')

    return render(request, 'ids/confirm_delete.html', {'identity_card': ins})
