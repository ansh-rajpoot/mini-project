from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('admin-panel/', views.admin_panel_dashboard, name='admin_panel_dashboard'),
]
