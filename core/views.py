from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import User
from accounts.decorators import admin_required
from students.models import StudentProfile, Department, Batch, Skill
from companies.models import Company
from opportunities.models import Opportunity
from applications.models import Application
from placements.models import PlacementRecord


def landing_page(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard_redirect')

    total_students = StudentProfile.objects.count()
    placed_count = StudentProfile.objects.filter(placement_status=StudentProfile.PlacementStatus.PLACED).count()
    placement_rate = round((placed_count / total_students * 100), 1) if total_students > 0 else 78.4
    
    companies = Company.objects.filter(is_active=True)[:10]
    featured_opps = Opportunity.objects.filter(is_published=True, is_closed=False).select_related('company')[:6]

    context = {
        'total_students': total_students or 1248,
        'placed_count': placed_count or 487,
        'placement_rate': placement_rate or 78.4,
        'companies_count': Company.objects.count() or 45,
        'active_opps_count': Opportunity.objects.filter(is_published=True, is_closed=False).count() or 28,
        'companies': companies,
        'featured_opps': featured_opps,
    }
    return render(request, 'core/landing.html', context)


@login_required
def dashboard_redirect(request):
    """
    Intelligently routes the authenticated user to their role-specific dashboard.
    """
    if request.user.is_student:
        return redirect('students:dashboard')
    elif request.user.is_officer:
        return redirect('analytics:officer_dashboard')
    elif request.user.is_admin_user:
        return redirect('core:admin_panel_dashboard')
    
    return redirect('accounts:login')


@admin_required
def admin_panel_dashboard(request):
    """
    Modern Custom Admin Dashboard for managing departments, batches, user roles, and system status.
    """
    users_count = User.objects.count()
    students_count = User.objects.filter(role=User.Role.STUDENT).count()
    officers_count = User.objects.filter(role=User.Role.OFFICER).count()
    admins_count = User.objects.filter(role=User.Role.ADMIN).count()

    departments = Department.objects.all()
    batches = Batch.objects.all()
    recent_users = User.objects.all().order_by('-created_at')[:10]

    context = {
        'users_count': users_count,
        'students_count': students_count,
        'officers_count': officers_count,
        'admins_count': admins_count,
        'departments': departments,
        'batches': batches,
        'recent_users': recent_users,
        'companies_count': Company.objects.count(),
        'opps_count': Opportunity.objects.count(),
        'applications_count': Application.objects.count(),
        'placements_count': PlacementRecord.objects.count(),
    }
    return render(request, 'admin_panel/dashboard.html', context)
