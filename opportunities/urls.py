from django.urls import path
from . import views

app_name = 'opportunities'

urlpatterns = [
    # Student routes
    path('opportunities/', views.student_opportunity_list, name='student_list'),
    path('opportunities/<slug:slug>/', views.student_opportunity_detail, name='student_detail'),
    path('opportunities/<slug:slug>/save/', views.toggle_save_opportunity, name='toggle_save'),
    path('opportunities/<slug:slug>/apply/', views.apply_opportunity, name='apply'),

    # Officer routes
    path('officer/opportunities/', views.officer_opportunity_list, name='officer_list'),
    path('officer/opportunities/create/', views.officer_opportunity_create, name='officer_create'),
    path('officer/opportunities/<slug:slug>/', views.officer_opportunity_detail, name='officer_detail'),
    path('officer/opportunities/<slug:slug>/edit/', views.officer_opportunity_edit, name='officer_edit'),
    path('officer/opportunities/<slug:slug>/candidates/', views.officer_opportunity_candidates, name='officer_candidates'),
]
