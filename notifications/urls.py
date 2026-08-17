from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('notifications/', views.notifications_list_view, name='list'),
    path('notifications/<int:pk>/read/', views.mark_as_read, name='mark_read'),
    path('notifications/mark-all-read/', views.mark_all_as_read, name='mark_all_read'),
]
