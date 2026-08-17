import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from accounts.decorators import officer_required
from .services import AnalyticsService
from students.models import StudentProfile, Department, Batch, Skill
from applications.models import Application
from placements.models import PlacementRecord


@officer_required
def officer_dashboard_view(request):
    batch_id = request.GET.get('batch')
    dept_id = request.GET.get('dept')

    metrics = AnalyticsService.get_officer_dashboard_metrics(batch_id=batch_id, department_id=dept_id)
    chart_data = AnalyticsService.get_chart_data()

    recent_applications = Application.objects.all().select_related('student__user', 'opportunity__company').order_by('-applied_at')[:6]
    recent_placements = PlacementRecord.objects.filter(verification_status='VERIFIED').select_related('student__user', 'company').order_by('-offer_date')[:6]

    batches = Batch.objects.all()
    departments = Department.objects.all()

    context = {
        'metrics': metrics,
        'chart_data_json': json.dumps(chart_data),
        'recent_applications': recent_applications,
        'recent_placements': recent_placements,
        'batches': batches,
        'departments': departments,
        'selected_batch': batch_id,
        'selected_dept': dept_id,
    }
    return render(request, 'officer/analytics/dashboard.html', context)


@officer_required
def officer_students_directory(request):
    query = request.GET.get('q', '').strip()
    dept_filter = request.GET.get('dept', '').strip()
    batch_filter = request.GET.get('batch', '').strip()
    status_filter = request.GET.get('status', '').strip()
    min_cgpa = request.GET.get('min_cgpa', '').strip()
    skill_filter = request.GET.get('skill', '').strip()

    students = StudentProfile.objects.all().select_related('user', 'department', 'batch').prefetch_related('skills', 'resumes').order_by('-cgpa')

    if query:
        students = students.filter(
            Q(user__full_name__icontains=query) |
            Q(user__email__icontains=query) |
            Q(roll_number__icontains=query)
        )
    if dept_filter:
        students = students.filter(department__code=dept_filter)
    if batch_filter:
        students = students.filter(batch_id=batch_filter)
    if status_filter:
        students = students.filter(placement_status=status_filter)
    if min_cgpa:
        try:
            students = students.filter(cgpa__gte=float(min_cgpa))
        except ValueError:
            pass
    if skill_filter:
        students = students.filter(skills__name__icontains=skill_filter).distinct()

    departments = Department.objects.all()
    batches = Batch.objects.all()
    skills = Skill.objects.all()[:20]

    context = {
        'students': students,
        'query': query,
        'dept_filter': dept_filter,
        'batch_filter': batch_filter,
        'status_filter': status_filter,
        'min_cgpa': min_cgpa,
        'skill_filter': skill_filter,
        'departments': departments,
        'batches': batches,
        'skills': skills,
        'status_choices': StudentProfile.PlacementStatus.choices,
        'total_count': students.count(),
    }
    return render(request, 'officer/students/list.html', context)


@officer_required
def officer_student_detail(request, pk):
    student = get_object_or_404(
        StudentProfile.objects.select_related('user', 'department', 'batch').prefetch_related(
            'studentskill_set__skill', 'projects', 'certifications', 'internships', 'resumes'
        ),
        pk=pk
    )
    completion = student.calculate_completion()
    applications = student.applications.select_related('opportunity__company').order_by('-applied_at')
    placements = student.placements.select_related('company')

    context = {
        'student': student,
        'completion': completion,
        'applications': applications,
        'placements': placements,
        'skills': student.studentskill_set.select_related('skill').all(),
        'projects': student.projects.all(),
        'certifications': student.certifications.all(),
        'internships': student.internships.all(),
        'resumes': student.resumes.all(),
    }
    return render(request, 'officer/students/detail.html', context)


@officer_required
def chart_data_api(request):
    data = AnalyticsService.get_chart_data()
    return JsonResponse(data)
