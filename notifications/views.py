from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Notification


@login_required
def notifications_list_view(request):
    filter_type = request.GET.get('filter', 'all')
    notifications = request.user.notifications.all()

    if filter_type == 'unread':
        notifications = notifications.filter(is_read=False)

    unread_count = request.user.notifications.filter(is_read=False).count()

    context = {
        'notifications': notifications,
        'filter_type': filter_type,
        'unread_count': unread_count,
    }
    return render(request, 'notifications/list.html', context)


@login_required
def mark_as_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notif.is_read = True
    notif.save()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok'})

    if notif.link_url:
        return redirect(notif.link_url)
    return redirect('notifications:list')


@login_required
def mark_all_as_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect('notifications:list')
