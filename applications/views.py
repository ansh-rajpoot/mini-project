from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from accounts.decorators import student_required, officer_required
from .models import Application, ApplicationTimeline
from opportunities.models import Opportunity
from students.models import Department, StudentProfile
from notifications.services import NotificationService


@student_required
def student_applications_list(request):
    profile = request.user.student_profile
    status_filter = request.GET.get('status', '').strip()

    applications = profile.applications.select_related('opportunity__company', 'resume_used').order_by('-applied_at')
    if status_filter:
        applications = applications.filter(status=status_filter)

    # Pipeline counts
    counts = {
        'total': profile.applications.count(),
        'applied': profile.applications.filter(status=Application.Status.APPLIED).count(),
        'in_progress': profile.applications.filter(status__in=[
            Application.Status.ASSESSMENT,
            Application.Status.SHORTLISTED,
            Application.Status.TECH_INTERVIEW,
            Application.Status.HR_INTERVIEW
        ]).count(),
        'selected': profile.applications.filter(status=Application.Status.SELECTED).count(),
        'rejected': profile.applications.filter(status=Application.Status.REJECTED).count(),
    }

    context = {
        'applications': applications,
        'status_filter': status_filter,
        'counts': counts,
        'status_choices': Application.Status.choices,
    }
    return render(request, 'student/applications/list.html', context)


@student_required
def student_application_detail(request, pk):
    profile = request.user.student_profile
    application = get_object_or_404(Application.objects.select_related('opportunity__company', 'resume_used'), pk=pk, student=profile)
    timeline = application.timeline.all().order_by('created_at')

    stages = [
        {'key': Application.Status.APPLIED, 'label': 'Applied', 'desc': 'Application received by company'},
        {'key': Application.Status.ASSESSMENT, 'label': 'Online Assessment', 'desc': 'Coding test & aptitude screening'},
        {'key': Application.Status.SHORTLISTED, 'label': 'Shortlisted', 'desc': 'Shortlisted for technical interviews'},
        {'key': Application.Status.TECH_INTERVIEW, 'label': 'Technical Interview', 'desc': 'Live technical problem solving'},
        {'key': Application.Status.HR_INTERVIEW, 'label': 'HR Interview', 'desc': 'Culture fit & offer discussion'},
        {'key': Application.Status.SELECTED, 'label': 'Selected / Offered', 'desc': 'Official placement offer released'},
    ]

    current_index = application.stage_index

    context = {
        'application': application,
        'timeline': timeline,
        'stages': stages,
        'current_index': current_index,
    }
    return render(request, 'student/applications/detail.html', context)


@student_required
def student_withdraw_application(request, pk):
    profile = request.user.student_profile
    application = get_object_or_404(Application, pk=pk, student=profile)
    
    if application.status in [Application.Status.SELECTED, Application.Status.REJECTED]:
        messages.error(request, "Cannot withdraw completed applications.")
        return redirect('applications:student_detail', pk=pk)

    application.status = Application.Status.WITHDRAWN
    application.stage_notes = "Application voluntarily withdrawn by candidate."
    application.save()

    messages.info(request, f"You have withdrawn your application for {application.opportunity.title}.")
    return redirect('applications:student_list')


@officer_required
def officer_applications_list(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    dept_filter = request.GET.get('dept', '').strip()
    opp_filter = request.GET.get('opp', '').strip()

    applications = Application.objects.all().select_related(
        'student__user', 'student__department', 'opportunity__company', 'resume_used'
    ).order_by('-applied_at')

    if query:
        applications = applications.filter(
            Q(student__user__full_name__icontains=query) |
            Q(student__roll_number__icontains=query) |
            Q(opportunity__title__icontains=query) |
            Q(opportunity__company__name__icontains=query)
        )
    if status_filter:
        applications = applications.filter(status=status_filter)
    if dept_filter:
        applications = applications.filter(student__department__code=dept_filter)
    if opp_filter:
        applications = applications.filter(opportunity_id=opp_filter)

    departments = Department.objects.all()
    opportunities = Opportunity.objects.filter(is_published=True).select_related('company')

    context = {
        'applications': applications,
        'query': query,
        'status_filter': status_filter,
        'dept_filter': dept_filter,
        'opp_filter': opp_filter,
        'departments': departments,
        'opportunities': opportunities,
        'status_choices': Application.Status.choices,
        'total_count': applications.count(),
    }
    return render(request, 'officer/applications/list.html', context)


@officer_required
def officer_application_detail(request, pk):
    application = get_object_or_404(
        Application.objects.select_related(
            'student__user', 'student__department', 'student__batch',
            'opportunity__company', 'resume_used'
        ),
        pk=pk
    )
    timeline = application.timeline.all().order_by('created_at')

    if request.method == 'POST':
        new_status = request.POST.get('status')
        notes = request.POST.get('stage_notes', '').strip()
        interview_time = request.POST.get('interview_scheduled_at', '').strip()
        interview_venue = request.POST.get('interview_link_or_venue', '').strip()

        if new_status and new_status in dict(Application.Status.choices):
            application.status = new_status
            application.stage_notes = notes
            
            if interview_time:
                try:
                    application.interview_scheduled_at = interview_time
                except Exception:
                    pass
            if interview_venue:
                application.interview_link_or_venue = interview_venue

            application.save()

            # Dispatch notification & email to student
            NotificationService.notify_application_stage_change(application)

            messages.success(request, f"Application status updated to '{application.get_status_display()}' and student notified!")
            return redirect('applications:officer_detail', pk=pk)

    context = {
        'application': application,
        'timeline': timeline,
        'status_choices': Application.Status.choices,
    }
    return render(request, 'officer/applications/detail.html', context)
