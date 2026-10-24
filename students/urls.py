from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('dashboard/', views.student_dashboard, name='dashboard'),
    path('profile/', views.student_profile_view, name='profile'),
    path('skills/add/', views.add_skill_view, name='add_skill'),
    path('skills/<int:skill_id>/delete/', views.delete_skill_view, name='delete_skill'),
    path('projects/add/', views.add_project_view, name='add_project'),
    path('projects/<int:pk>/delete/', views.delete_project_view, name='delete_project'),
    path('certifications/add/', views.add_certification_view, name='add_certification'),
    path('certifications/<int:pk>/delete/', views.delete_certification_view, name='delete_certification'),
    path('internships/add/', views.add_internship_view, name='add_internship'),
    path('internships/<int:pk>/delete/', views.delete_internship_view, name='delete_internship'),
    path('resumes/', views.resume_manager_view, name='resumes'),
    path('resumes/<int:pk>/set-primary/', views.set_primary_resume_view, name='set_primary_resume'),
    path('resumes/<int:pk>/analyze/', views.analyze_resume_view, name='analyze_resume'),
    path('resumes/sync-skills/', views.sync_resume_skills_view, name='sync_resume_skills'),
    path('resumes/<int:pk>/delete/', views.delete_resume_view, name='delete_resume'),
    path('resumes/<int:pk>/download/', views.download_resume_view, name='download_resume'),
    path('resume-analyzer/', views.resume_analyzer_view, name='resume_analyzer'),
    path('api/job-match/', views.api_job_match_view, name='api_job_match'),
]
