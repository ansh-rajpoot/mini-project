from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, FileResponse, Http404
from accounts.decorators import student_required
from .models import StudentProfile, Resume, Project, Certification, InternshipExperience, Skill, StudentSkill
from .forms import StudentProfileUpdateForm, ResumeUploadForm, ProjectForm, CertificationForm, InternshipExperienceForm, AddSkillForm
from opportunities.services import SmartRecommendationService
from applications.models import Application
from notifications.models import Notification


@student_required
def student_dashboard(request):
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        messages.error(request, "Student profile not found. Please complete your registration.")
        return redirect('accounts:login')

    # Profile completion metrics
    completion = profile.calculate_completion()

    # Application pipeline summary
    total_apps = profile.applications.count()
    shortlisted_apps = profile.applications.filter(status__in=[
        Application.Status.SHORTLISTED,
        Application.Status.TECH_INTERVIEW,
        Application.Status.HR_INTERVIEW,
        Application.Status.SELECTED
    ]).count()
    interview_apps = profile.applications.filter(status__in=[
        Application.Status.TECH_INTERVIEW,
        Application.Status.HR_INTERVIEW
    ]).count()
    offers_count = profile.applications.filter(status=Application.Status.SELECTED).count()

    # Smart recommended opportunities
    recommended_opportunities = SmartRecommendationService.get_recommendations_for_student(profile, limit=4)

    # Saved opportunities
    saved_opportunities = profile.saved_opportunities.select_related('opportunity__company')[:4]

    # Recent notifications
    recent_notifications = request.user.notifications.all()[:5]

    context = {
        'profile': profile,
        'completion': completion,
        'total_apps': total_apps,
        'shortlisted_apps': shortlisted_apps,
        'interview_apps': interview_apps,
        'offers_count': offers_count,
        'recommended_opportunities': recommended_opportunities,
        'saved_opportunities': saved_opportunities,
        'recent_notifications': recent_notifications,
    }
    return render(request, 'student/dashboard.html', context)


@student_required
def student_profile_view(request):
    profile = request.user.student_profile

    if request.method == 'POST' and 'update_profile' in request.POST:
        form = StudentProfileUpdateForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your student profile has been updated!")
            return redirect('students:profile')
    else:
        form = StudentProfileUpdateForm(instance=profile)

    skill_form = AddSkillForm()
    project_form = ProjectForm()
    cert_form = CertificationForm()
    intern_form = InternshipExperienceForm()
    resume_form = ResumeUploadForm()

    completion = profile.calculate_completion()

    context = {
        'profile': profile,
        'form': form,
        'skill_form': skill_form,
        'project_form': project_form,
        'cert_form': cert_form,
        'intern_form': intern_form,
        'resume_form': resume_form,
        'completion': completion,
        'skills': profile.studentskill_set.select_related('skill').all(),
        'projects': profile.projects.all(),
        'certifications': profile.certifications.all(),
        'internships': profile.internships.all(),
        'resumes': profile.resumes.all(),
    }
    return render(request, 'student/profile.html', context)


@student_required
def add_skill_view(request):
    if request.method == 'POST':
        form = AddSkillForm(request.POST)
        if form.is_valid():
            skill_name = form.cleaned_data['skill_name'].strip()
            proficiency = form.cleaned_data['proficiency']
            skill, _ = Skill.objects.get_or_create(name=skill_name)
            
            StudentSkill.objects.update_or_create(
                student=request.user.student_profile,
                skill=skill,
                defaults={'proficiency': proficiency}
            )
            messages.success(request, f"Skill '{skill.name}' added to your profile!")
    return redirect('students:profile')


@student_required
def delete_skill_view(request, skill_id):
    student_skill = get_object_or_404(StudentSkill, student=request.user.student_profile, skill_id=skill_id)
    student_skill.delete()
    messages.info(request, "Skill removed from profile.")
    return redirect('students:profile')


@student_required
def add_project_view(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            proj = form.save(commit=False)
            proj.student = request.user.student_profile
            proj.save()
            messages.success(request, f"Project '{proj.title}' added!")
    return redirect('students:profile')


@student_required
def delete_project_view(request, pk):
    proj = get_object_or_404(Project, pk=pk, student=request.user.student_profile)
    proj.delete()
    messages.info(request, "Project deleted.")
    return redirect('students:profile')


@student_required
def add_certification_view(request):
    if request.method == 'POST':
        form = CertificationForm(request.POST)
        if form.is_valid():
            cert = form.save(commit=False)
            cert.student = request.user.student_profile
            cert.save()
            messages.success(request, f"Certification '{cert.title}' added!")
    return redirect('students:profile')


@student_required
def delete_certification_view(request, pk):
    cert = get_object_or_404(Certification, pk=pk, student=request.user.student_profile)
    cert.delete()
    messages.info(request, "Certification removed.")
    return redirect('students:profile')


@student_required
def add_internship_view(request):
    if request.method == 'POST':
        form = InternshipExperienceForm(request.POST)
        if form.is_valid():
            exp = form.save(commit=False)
            exp.student = request.user.student_profile
            exp.save()
            messages.success(request, f"Experience at '{exp.company_name}' added!")
    return redirect('students:profile')


@student_required
def delete_internship_view(request, pk):
    exp = get_object_or_404(InternshipExperience, pk=pk, student=request.user.student_profile)
    exp.delete()
    messages.info(request, "Experience removed.")
    return redirect('students:profile')


@student_required
def resume_manager_view(request):
    profile = request.user.student_profile
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.student = profile
            resume.original_filename = request.FILES['file'].name
            resume.save()
            messages.success(request, f"Resume '{resume.original_filename}' uploaded successfully!")
            return redirect('students:resumes')
        else:
            for err in form.errors.values():
                messages.error(request, err)
    else:
        form = ResumeUploadForm()

    resumes = profile.resumes.all()
    return render(request, 'student/resumes.html', {'resumes': resumes, 'form': form, 'profile': profile})


@student_required
def set_primary_resume_view(request, pk):
    profile = request.user.student_profile
    resume = get_object_or_404(Resume, pk=pk, student=profile)
    Resume.objects.filter(student=profile).update(is_primary=False)
    resume.is_primary = True
    resume.save()
    messages.success(request, f"'{resume.original_filename}' set as primary resume.")
    return redirect('students:resumes')


@student_required
def delete_resume_view(request, pk):
    profile = request.user.student_profile
    resume = get_object_or_404(Resume, pk=pk, student=profile)
    resume.delete()
    # If other resumes exist and none is primary, make latest primary
    remaining = profile.resumes.first()
    if remaining and not profile.resumes.filter(is_primary=True).exists():
        remaining.is_primary = True
        remaining.save()
    messages.info(request, "Resume removed.")
    return redirect('students:resumes')


@student_required
def download_resume_view(request, pk):
    resume = get_object_or_404(Resume, pk=pk)
    # Check permissions: owner or placement officer
    if request.user.is_student and resume.student.user != request.user:
        raise Http404("Not permitted")
    
    if not resume.file:
        raise Http404("File not found")
    
    return FileResponse(resume.file.open(), as_attachment=True, filename=resume.original_filename)
