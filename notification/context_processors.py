from .models import Notification


def less_notifications(request):
    if request.user.is_authenticated:
        return {
            'notifications': Notification.objects.filter(
                user=request.user,
                is_read=False
            ).order_by('-created_at')[:5],
            'notification_count': Notification.objects.filter(
                user=request.user,
                is_read=False
            ).count()
        }
    return {}
