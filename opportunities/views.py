from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from accounts.decorators import student_required, officer_required
from .models import Opportunity, SavedOpportunity
from .forms import OpportunityForm
from .services import OpportunityEligibilityService, SmartRecommendationService
from students.models import Department, Skill
from applications.models import Application
from notifications.services import NotificationService


@student_required
def student_opportunity_list(request):
    profile = request.user.student_profile
    query = request.GET.get('q', '').strip()
    job_type = request.GET.get('job_type', '').strip()
    work_mode = request.GET.get('work_mode', '').strip()
    department_filter = request.GET.get('dept', '').strip()
    eligible_only = request.GET.get('eligible_only', '') == '1'
    high_match = request.GET.get('high_match', '') == '1'

    opps = Opportunity.objects.filter(is_published=True, is_closed=False).select_related('company').prefetch_related('required_skills', 'eligible_departments')

    if query:
        opps = opps.filter(
            Q(title__icontains=query) |
            Q(company__name__icontains=query) |
            Q(location__icontains=query) |
            Q(description__icontains=query) |
            Q(required_skills__name__icontains=query)
        ).distinct()

    if job_type:
        opps = opps.filter(job_type=job_type)
    if work_mode:
        opps = opps.filter(work_mode=work_mode)
    if department_filter:
        opps = opps.filter(eligible_departments__code=department_filter)

    # Calculate match scores and eligibility for all
    evaluated_opps = []
    saved_ids = set(SavedOpportunity.objects.filter(student=profile).values_list('opportunity_id', flat=True))
    applied_ids = set(Application.objects.filter(student=profile).values_list('opportunity_id', flat=True))

    for opp in opps:
        analysis = SmartRecommendationService.calculate_match_score(profile, opp)
        opp.match_analysis = analysis
        opp.is_saved = opp.id in saved_ids
        opp.is_applied = opp.id in applied_ids
        job_match = analysis.get('job_match', {})
        opp.matched_skills = job_match.get('matched_skills', [])
        opp.missing_skills = job_match.get('missing_skills', [])
        opp.skill_match_pct = job_match.get('skill_match_pct', 0)
        opp.match_tier = analysis.get('match_tier', 'Moderate Match')
        
        if eligible_only and not analysis['eligibility']['is_eligible']:
            continue
        if high_match and analysis['score'] < 60:
            continue

        evaluated_opps.append(opp)

    # Sort by match score descending (best resume matches first)
    evaluated_opps.sort(key=lambda x: x.match_analysis['score'], reverse=True)

    departments = Department.objects.all()
    primary_resume = profile.primary_resume
    tech_knowledge = primary_resume.analysis_summary.get('tech_knowledge') if primary_resume else None

    context = {
        'opportunities': evaluated_opps,
        'query': query,
        'job_type': job_type,
        'work_mode': work_mode,
        'dept_filter': department_filter,
        'eligible_only': eligible_only,
        'high_match': high_match,
        'departments': departments,
        'job_type_choices': Opportunity.JobType.choices,
        'work_mode_choices': Opportunity.WorkMode.choices,
        'total_count': len(evaluated_opps),
        'primary_resume': primary_resume,
        'tech_knowledge': tech_knowledge,
    }
    return render(request, 'student/opportunities/list.html', context)


@student_required
def student_opportunity_detail(request, slug):
    profile = request.user.student_profile
    opp = get_object_or_404(Opportunity.objects.select_related('company').prefetch_related('required_skills', 'eligible_departments', 'eligible_batches'), slug=slug)

    analysis = SmartRecommendationService.calculate_match_score(profile, opp)
    existing_application = Application.objects.filter(student=profile, opportunity=opp).first()
    is_saved = SavedOpportunity.objects.filter(student=profile, opportunity=opp).exists()
    job_match = analysis.get('job_match') or JobProfileMatchService.calculate_job_match(profile, opp)

    context = {
        'opp': opp,
        'analysis': analysis,
        'job_match': job_match,
        'eligibility': analysis['eligibility'],
        'existing_application': existing_application,
        'is_saved': is_saved,
        'primary_resume': profile.primary_resume,
    }
    return render(request, 'student/opportunities/detail.html', context)


@student_required
def toggle_save_opportunity(request, slug):
    profile = request.user.student_profile
    opp = get_object_or_404(Opportunity, slug=slug)
    saved_item = SavedOpportunity.objects.filter(student=profile, opportunity=opp).first()

    if saved_item:
        saved_item.delete()
        messages.info(request, f"Removed '{opp.title}' from saved opportunities.")
    else:
        SavedOpportunity.objects.create(student=profile, opportunity=opp)
        messages.success(request, f"Saved '{opp.title}' to your bookmarks!")

    next_url = request.META.get('HTTP_REFERER') or 'opportunities:student_list'
    return redirect(next_url)


@student_required
def apply_opportunity(request, slug):
    profile = request.user.student_profile
    opp = get_object_or_404(Opportunity, slug=slug)

    if not opp.is_active:
        messages.error(request, "This opportunity is no longer accepting applications.")
        return redirect('opportunities:student_detail', slug=slug)

    # Eligibility validation
    eligibility = OpportunityEligibilityService.check_eligibility(profile, opp)
    if not eligibility['is_eligible']:
        unmet_text = "; ".join(eligibility['unmet_criteria'])
        messages.error(request, f"You do not satisfy the eligibility criteria: {unmet_text}")
        return redirect('opportunities:student_detail', slug=slug)

    # Check if already applied
    if Application.objects.filter(student=profile, opportunity=opp).exists():
        messages.warning(request, "You have already applied for this opportunity.")
        return redirect('applications:student_list')

    # Create application
    primary_resume = profile.primary_resume
    is_external = opp.is_external or bool(opp.external_apply_url)
    
    app = Application.objects.create(
        student=profile,
        opportunity=opp,
        status=Application.Status.APPLIED,
        resume_used=primary_resume,
        is_external_application=is_external
    )

    messages.success(request, f"🎉 Application submitted successfully for {opp.title} at {opp.company.name}!")
    
    # If external apply URL exists, redirect there after recording internal application
    if opp.external_apply_url:
        return render(request, 'student/opportunities/applied_external.html', {
            'opp': opp,
            'application': app
        })

    return redirect('applications:student_detail', pk=app.pk)


@officer_required
def officer_opportunity_list(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    opps = Opportunity.objects.all().select_related('company').prefetch_related('applications')
    if query:
        opps = opps.filter(
            Q(title__icontains=query) |
            Q(company__name__icontains=query) |
            Q(location__icontains=query)
        )
    if status_filter == 'active':
        opps = opps.filter(is_published=True, is_closed=False)
    elif status_filter == 'closed':
        opps = opps.filter(is_closed=True)
    elif status_filter == 'draft':
        opps = opps.filter(is_published=False)

    # Attach stats
    opp_list = []
    for opp in opps:
        eligible_count = OpportunityEligibilityService.get_eligible_students_qs(opp).count()
        apps_count = opp.applications.count()
        opp_list.append({
            'opp': opp,
            'eligible_count': eligible_count,
            'apps_count': apps_count
        })

    context = {
        'opp_list': opp_list,
        'query': query,
        'status_filter': status_filter,
        'total_count': Opportunity.objects.count(),
    }
    return render(request, 'officer/opportunities/list.html', context)


@officer_required
def officer_opportunity_create(request):
    if request.method == 'POST':
        form = OpportunityForm(request.POST)
        if form.is_valid():
            opp = form.save(commit=False)
            opp.created_by = request.user
            opp.save()
            form.save_m2m() # save M2M relationships

            # Auto notify eligible students if published
            if opp.is_published:
                eligible_students = OpportunityEligibilityService.get_eligible_students_qs(opp)
                NotificationService.notify_new_opportunity(opp, eligible_students)
                messages.success(request, f"Opportunity created and {eligible_students.count()} eligible students notified!")
            else:
                messages.success(request, "Opportunity created as draft.")

            return redirect('opportunities:officer_detail', slug=opp.slug)
    else:
        form = OpportunityForm()

    return render(request, 'officer/opportunities/form.html', {'form': form, 'title': 'Create New Recruitment Opportunity'})


@officer_required
def officer_opportunity_edit(request, slug):
    opp = get_object_or_404(Opportunity, slug=slug)
    if request.method == 'POST':
        form = OpportunityForm(request.POST, instance=opp)
        if form.is_valid():
            form.save()
            messages.success(request, f"Opportunity '{opp.title}' updated successfully.")
            return redirect('opportunities:officer_detail', slug=opp.slug)
    else:
        form = OpportunityForm(instance=opp)

    return render(request, 'officer/opportunities/form.html', {'form': form, 'opp': opp, 'title': f'Edit {opp.title}'})


@officer_required
def officer_opportunity_detail(request, slug):
    opp = get_object_or_404(Opportunity.objects.select_related('company'), slug=slug)
    applications = opp.applications.select_related('student__user', 'student__department').order_by('-applied_at')
    eligible_students = OpportunityEligibilityService.get_eligible_students_qs(opp)

    context = {
        'opp': opp,
        'applications': applications,
        'eligible_students_count': eligible_students.count(),
        'total_applications_count': applications.count(),
    }
    return render(request, 'officer/opportunities/detail.html', context)


@officer_required
def officer_opportunity_candidates(request, slug):
    opp = get_object_or_404(Opportunity, slug=slug)
    eligible_students = OpportunityEligibilityService.get_eligible_students_qs(opp).select_related('user', 'department', 'batch')
    
    # Check which students have applied
    applied_student_ids = set(opp.applications.values_list('student_id', flat=True))

    candidate_roster = []
    for s in eligible_students:
        candidate_roster.append({
            'student': s,
            'has_applied': s.id in applied_student_ids,
        })

    context = {
        'opp': opp,
        'candidate_roster': candidate_roster,
        'eligible_count': eligible_students.count(),
        'applied_count': len(applied_student_ids),
    }
    return render(request, 'officer/opportunities/candidates.html', context)
