from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    # Student routes
    path('my-applications/', views.student_applications_list, name='student_list'),
    path('my-applications/<int:pk>/', views.student_application_detail, name='student_detail'),
    path('my-applications/<int:pk>/withdraw/', views.student_withdraw_application, name='student_withdraw'),

    # Officer routes
    path('officer/applications/', views.officer_applications_list, name='officer_list'),
    path('officer/applications/<int:pk>/', views.officer_application_detail, name='officer_detail'),
]
