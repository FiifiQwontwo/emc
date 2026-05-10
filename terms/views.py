import os
from django.conf import settings
from django.http import Http404, HttpResponse

from terms.forms import TermsAndConditionsForm
from terms.models import TermsAndConditions
from urllib.parse import urlencode
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse


# Create your views here.

def terms_condition(request, filename):
    media_path = settings.MEDIA_ROOT
    file_path = os.path.join(media_path, 'pdfs', filename)

    print("MEDIA ROOT:", media_path)
    print("LOOKING FOR FILE:", file_path)
    print("FILE EXISTS:", os.path.isfile(file_path))

    if not os.path.isfile(file_path):
        raise Http404("File not found.")

    with open(file_path, 'rb') as pdf_file:
        response = HttpResponse(pdf_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response


def privacy(request, filename):
    media_path = settings.MEDIA_ROOT
    file_path = os.path.join(media_path, 'pdfs', filename)
    if not os.path.isfile(file_path):
        raise Http404("File not found.")

    if not file_path.lower().endswith('.pdf'):
        return HttpResponse("Invalid file type. Only PDFs are allowed.", status=400)

    with open(file_path, 'rb') as pdf_file:
        response = HttpResponse(pdf_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'  # 'attachment' forces download
        return response


def List_Terms(request):
    dis = TermsAndConditions.objects.all().order_by('id')
    clipage = Paginator(dis, 10)
    page_num = request.GET.get('page', 1)
    try:
        page = clipage.page(page_num)
    except EmptyPage:
        page = clipage.page(1)

    context = {
        'dis': page
    }
    return render(request, 'terms/list.html', context)


# Create your views here.
def terms_add(request):
    user = request.user

    if not user.is_authenticated:
        messages.error(request, "You must be logged in to add an Terms.")
        return redirect('custom_user:login_url')

    if not (user.is_superuser or hasattr(user, 'staff')):
        messages.error(request, "Access denied. Only  admins can add an ID.")
        next_url = request.get_full_path()
        login_url = reverse('custom_user:login_url')
        return redirect(f'{login_url}?{urlencode({"next": next_url})}')

    if request.method == 'POST':
        form = TermsAndConditionsForm(request.POST, request.FILES)
        if form.is_valid():
            terms = form.save(commit=False)
            terms.save()

            messages.success(
                request,
                f"The Terms condition   has been successfully added."
            )
            return redirect('terms:list_terms_url')
        else:
            messages.error(request, 'Invalid form data. Please check the fields.')

    else:
        form = TermsAndConditionsForm()

    return render(request, 'terms/add.html', {'form': form})

