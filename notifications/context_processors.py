from .models import Notification

def notifications_unread_count(request):
    if request.user.is_authenticated:
        unread_qs = Notification.objects.filter(recipient=request.user, is_read=False)
        unread_count = unread_qs.count()
        recent_notifications = Notification.objects.filter(recipient=request.user)[:5]
        return {
            'nav_unread_notifications_count': unread_count,
            'nav_recent_notifications': recent_notifications,
        }
    return {
        'nav_unread_notifications_count': 0,
        'nav_recent_notifications': [],
    }
