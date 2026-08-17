from django.urls import path
from . import views

app_name = 'placements'

urlpatterns = [
    path('officer/placements/', views.officer_placements_list, name='officer_list'),
    path('officer/placements/create/', views.officer_placement_create, name='officer_create'),
    path('officer/placements/<int:pk>/verify/', views.officer_placement_verify, name='officer_verify'),
]
