from django.shortcuts import redirect, get_object_or_404
from .models import Notification


# Create your views here.

def mark_as_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    if notification.url:
        return redirect(notification.url)
    return redirect('home')
