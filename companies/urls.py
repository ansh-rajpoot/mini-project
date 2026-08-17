from django.urls import path
from . import views

app_name = 'companies'

urlpatterns = [
    path('officer/companies/', views.officer_companies_list, name='officer_list'),
    path('officer/companies/create/', views.officer_company_create, name='officer_create'),
    path('officer/companies/<slug:slug>/', views.officer_company_detail, name='officer_detail'),
    path('officer/companies/<slug:slug>/edit/', views.officer_company_edit, name='officer_edit'),
]
