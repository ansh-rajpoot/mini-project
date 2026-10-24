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
    elif request.method == 'POST' and 'upload_resume' in request.POST:
        resume_form = ResumeUploadForm(request.POST, request.FILES)
        if resume_form.is_valid():
            resume = resume_form.save(commit=False)
            resume.student = profile
            resume.original_filename = request.FILES['file'].name
            resume.is_primary = True
            resume.save()
            try:
                skills, analysis = ResumeAnalyzerService.analyze_resume(resume)
                synced = ResumeAnalyzerService.sync_skills_to_student_profile(
                    profile, skills, tech_knowledge=analysis.get('tech_knowledge')
                )
                messages.success(
                    request, 
                    f"🎉 Resume '{resume.original_filename}' uploaded! Automatically extracted {len(skills)} skills and synchronized with your student profile."
                )
            except Exception as e:
                messages.warning(request, f"Resume uploaded, but automatic skill extraction encountered an issue: {e}")
            return redirect('students:profile')
        else:
            for err in resume_form.errors.values():
                messages.error(request, err)
            return redirect('students:profile')
    else:
        form = StudentProfileUpdateForm(instance=profile)

    skill_form = AddSkillForm()
    project_form = ProjectForm()
    cert_form = CertificationForm()
    intern_form = InternshipExperienceForm()
    resume_form = ResumeUploadForm()

    completion = profile.calculate_completion()
    primary_resume = profile.primary_resume
    tech_knowledge = primary_resume.analysis_summary.get('tech_knowledge') if primary_resume else None
    tech_stack = primary_resume.analysis_summary.get('tech_stack') if primary_resume else None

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
        'primary_resume': primary_resume,
        'tech_knowledge': tech_knowledge,
        'tech_stack': tech_stack,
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
    messages.info(request, "Project removed.")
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


from django.http import JsonResponse
from .services.resume_analyzer import ResumeAnalyzerService
from opportunities.models import Opportunity
from opportunities.services import JobProfileMatchService


@student_required
def resume_manager_view(request):
    profile = request.user.student_profile
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.student = profile
            resume.original_filename = request.FILES['file'].name
            # Make newly uploaded resume primary
            resume.is_primary = True
            resume.save()
            
            # Auto-run Resume Analyzer and Sync Skills to Profile
            try:
                skills, analysis = ResumeAnalyzerService.analyze_resume(resume)
                synced = ResumeAnalyzerService.sync_skills_to_student_profile(
                    profile, skills, tech_knowledge=analysis.get('tech_knowledge')
                )
                domains_count = len(analysis.get('tech_knowledge', {}).get('domains', []))
                messages.success(
                    request, 
                    f"🎉 Resume '{resume.original_filename}' uploaded! Automatically extracted {len(skills)} technical skills across {domains_count} knowledge domains and synchronized with your profile. Matching jobs are shown below!"
                )
            except Exception as e:
                messages.warning(request, f"Resume uploaded, but automatic skill extraction encountered an issue: {e}")
                
            return redirect('students:resumes')
        else:
            for err in form.errors.values():
                messages.error(request, err)
    else:
        form = ResumeUploadForm()

    resumes = profile.resumes.all()
    # Check if any resume needs initial analysis
    for r in resumes:
        if not r.parsed_at and r.file:
            try:
                skills, analysis = ResumeAnalyzerService.analyze_resume(r)
                if r.is_primary:
                    ResumeAnalyzerService.sync_skills_to_student_profile(
                        profile, skills, tech_knowledge=analysis.get('tech_knowledge')
                    )
            except Exception:
                pass

    primary_resume = profile.primary_resume
    tech_knowledge = primary_resume.analysis_summary.get('tech_knowledge') if primary_resume else None
    tech_stack = primary_resume.analysis_summary.get('tech_stack') if primary_resume else None

    # Get recommended jobs matching this resume
    matched_jobs = SmartRecommendationService.get_recommendations_for_student(profile, limit=6)

    context = {
        'resumes': resumes,
        'form': form,
        'profile': profile,
        'primary_resume': primary_resume,
        'tech_knowledge': tech_knowledge,
        'tech_stack': tech_stack,
        'matched_jobs': matched_jobs,
    }
    return render(request, 'student/resumes.html', context)


@student_required
def analyze_resume_view(request, pk):
    profile = request.user.student_profile
    resume = get_object_or_404(Resume, pk=pk, student=profile)
    
    try:
        skills, analysis = ResumeAnalyzerService.analyze_resume(resume)
        synced = ResumeAnalyzerService.sync_skills_to_student_profile(
            profile, skills, tech_knowledge=analysis.get('tech_knowledge')
        )
        messages.success(
            request, 
            f"Resume '{resume.original_filename}' successfully analyzed! Extracted {len(skills)} skills (ATS Score: {analysis.get('ats_score', 0)}/100) and updated your profile."
        )
    except Exception as e:
        messages.error(request, f"Failed to analyze resume: {e}")

    redirect_to = request.GET.get('next', 'students:resumes')
    if redirect_to == 'analyzer':
        return redirect('students:resume_analyzer')
    return redirect('students:resumes')


@student_required
def sync_resume_skills_view(request):
    profile = request.user.student_profile
    primary_resume = profile.primary_resume

    if not primary_resume:
        messages.warning(request, "No uploaded resume found. Please upload a PDF resume first to extract skills.")
        return redirect('students:resumes')

    try:
        skills, analysis = ResumeAnalyzerService.analyze_resume(primary_resume)
        synced = ResumeAnalyzerService.sync_skills_to_student_profile(
            profile, skills, clear_existing=False, tech_knowledge=analysis.get('tech_knowledge')
        )
        messages.success(
            request, 
            f"Successfully synchronized {synced} technical skills from your primary resume '{primary_resume.original_filename}' to your profile!"
        )
    except Exception as e:
        messages.error(request, f"Skill synchronization failed: {e}")

    return redirect('students:profile')


@student_required
def resume_analyzer_view(request):
    profile = request.user.student_profile
    primary_resume = profile.primary_resume

    # Ensure primary resume is analyzed
    if primary_resume and (not primary_resume.parsed_at or not primary_resume.extracted_skills):
        try:
            skills, _ = ResumeAnalyzerService.analyze_resume(primary_resume)
            ResumeAnalyzerService.sync_skills_to_student_profile(profile, skills)
        except Exception:
            pass

    opportunities = list(Opportunity.objects.filter(is_published=True, is_closed=False).select_related('company').prefetch_related('required_skills'))

    selected_opp_slug = request.GET.get('opp', '')
    selected_opp = None
    if selected_opp_slug:
        selected_opp = next((o for o in opportunities if o.slug == selected_opp_slug), None)
    if not selected_opp and opportunities:
        selected_opp = opportunities[0]

    job_match = None
    if selected_opp:
        job_match = JobProfileMatchService.calculate_job_match(profile, selected_opp, primary_resume)

    # Group extracted skills by category
    skills_by_category = {}
    if primary_resume and primary_resume.extracted_skills:
        for sk in primary_resume.extracted_skills:
            cat = sk.get('category', 'OTHER')
            skills_by_category.setdefault(cat, []).append(sk)

    context = {
        'profile': profile,
        'primary_resume': primary_resume,
        'resumes': profile.resumes.all(),
        'opportunities': opportunities,
        'selected_opp': selected_opp,
        'job_match': job_match,
        'skills_by_category': skills_by_category,
    }
    return render(request, 'student/resume_analyzer.html', context)


@student_required
def api_job_match_view(request):
    profile = request.user.student_profile
    opp_id = request.GET.get('opp_id')
    resume_id = request.GET.get('resume_id')

    if not opp_id:
        return JsonResponse({'error': 'Missing opp_id parameter'}, status=400)

    opp = get_object_or_404(Opportunity.objects.select_related('company').prefetch_related('required_skills'), id=opp_id)
    resume = None
    if resume_id:
        resume = get_object_or_404(Resume, id=resume_id, student=profile)
    else:
        resume = profile.primary_resume

    match_result = JobProfileMatchService.calculate_job_match(profile, opp, resume)
    return JsonResponse({
        'status': 'success',
        'opportunity': {
            'id': opp.id,
            'title': opp.title,
            'company': opp.company.name,
            'salary': opp.salary_or_stipend,
            'location': opp.location,
            'job_type': opp.get_job_type_display(),
        },
        'match': match_result,
    })


@student_required
def set_primary_resume_view(request, pk):
    profile = request.user.student_profile
    resume = get_object_or_404(Resume, pk=pk, student=profile)
    Resume.objects.filter(student=profile).update(is_primary=False)
    resume.is_primary = True
    resume.save()
    
    # Auto-sync skills from new primary resume
    try:
        if not resume.extracted_skills:
            skills, _ = ResumeAnalyzerService.analyze_resume(resume)
        else:
            skills = resume.extracted_skills
        ResumeAnalyzerService.sync_skills_to_student_profile(profile, skills)
    except Exception:
        pass
        
    messages.success(request, f"'{resume.original_filename}' set as primary resume and skills synchronized to profile.")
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
        try:
            if remaining.extracted_skills:
                ResumeAnalyzerService.sync_skills_to_student_profile(profile, remaining.extracted_skills)
        except Exception:
            pass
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
