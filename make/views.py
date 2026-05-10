import re

import unicodedata
from MySQLdb import IntegrityError
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.http import HttpResponseServerError
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from custom_user.decorator import staff_required
from make.forms import MakeRegForm
from make.makes import scrape_makes
from make.models import Make


# Create your views here.

def slugify(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode('ascii')
    value = re.sub(r'[^\w\s-]', '', value).strip().lower()
    return re.sub(r'[-\s]+', '-', value)


@staff_required
def ListMakes(request):
    dis = Make.objects.all().order_by('id')
    clipage = Paginator(dis, 10)
    page_num = request.GET.get('page', 1)
    try:
        page = clipage.page(page_num)
    except EmptyPage:
        page = clipage.page(1)

    context = {
        'dis': page
    }
    return render(request, 'makes/list.html', context)


@staff_required
def add_makes(request):
    if request.method == 'POST':
        form = MakeRegForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                make_add = form.save(commit=False)
                make_add.save()
                messages.success(request, "Vehicle Make  added successfully.")
                return redirect('make:list_makes_url')
            except IntegrityError as e:
                messages.error(request, f'An error occurred while adding a make: {e}')
        else:
            messages.error(request, 'Invalid form data. Please check the fields.')
    else:
        form = MakeRegForm()
    context = {'form': form}
    return render(request, 'makes/add.html', context)


@staff_required
def make_details(request, slug):
    try:
        makes = get_object_or_404(Make, slug=slug)
        context = {
            'makes': makes
        }
        return render(request, 'makes/details.html', context)
    except Make.DoesNotExist:

        return HttpResponseServerError('No Makes found')
    except Exception as e:
        return HttpResponseServerError("an error occurred" + str(e))


class ScrapeMakesView(View):
    def get(self,request):
        try:
            scrape_makes()
            messages.success(request, "Car Makes Scraped Successfully")
        except Exception as e:
            messages.error(request, f"Error while Scraping Makes: {e}")
        return redirect('make:list_makes_url')
