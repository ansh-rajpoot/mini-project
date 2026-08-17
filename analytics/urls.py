from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('officer/dashboard/', views.officer_dashboard_view, name='officer_dashboard'),
    path('officer/students/', views.officer_students_directory, name='officer_students'),
    path('officer/students/<int:pk>/', views.officer_student_detail, name='officer_student_detail'),
    path('officer/api/chart-data/', views.chart_data_api, name='chart_data_api'),
]
