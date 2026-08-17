from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from accounts.decorators import officer_required
from .models import Company
from .forms import CompanyForm
from opportunities.models import Opportunity
from placements.models import PlacementRecord


@officer_required
def officer_companies_list(request):
    query = request.GET.get('q', '').strip()
    tier_filter = request.GET.get('tier', '').strip()

    companies = Company.objects.all()
    if query:
        companies = companies.filter(
            Q(name__icontains=query) |
            Q(industry__icontains=query) |
            Q(headquarters__icontains=query)
        )
    if tier_filter:
        companies = companies.filter(tier=tier_filter)

    # Attach stats to each company object
    company_data = []
    for comp in companies:
        stats = comp.get_stats()
        company_data.append({
            'company': comp,
            'stats': stats
        })

    context = {
        'company_data': company_data,
        'query': query,
        'tier_filter': tier_filter,
        'tier_choices': Company.Tier.choices,
        'total_companies': Company.objects.count(),
    }
    return render(request, 'officer/companies/list.html', context)


@officer_required
def officer_company_create(request):
    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES)
        if form.is_valid():
            company = form.save()
            messages.success(request, f"Company '{company.name}' added successfully!")
            return redirect('companies:officer_detail', slug=company.slug)
    else:
        form = CompanyForm()

    return render(request, 'officer/companies/form.html', {'form': form, 'title': 'Register New Company'})


@officer_required
def officer_company_edit(request, slug):
    company = get_object_or_404(Company, slug=slug)
    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, f"Company '{company.name}' updated successfully!")
            return redirect('companies:officer_detail', slug=company.slug)
    else:
        form = CompanyForm(instance=company)

    return render(request, 'officer/companies/form.html', {'form': form, 'company': company, 'title': f'Edit {company.name}'})


@officer_required
def officer_company_detail(request, slug):
    company = get_object_or_404(Company, slug=slug)
    stats = company.get_stats()
    opportunities = company.opportunities.all().order_by('-created_at')
    placements = company.placements.filter(verification_status='VERIFIED').select_related('student__user', 'student__department')

    context = {
        'company': company,
        'stats': stats,
        'opportunities': opportunities,
        'placements': placements,
    }
    return render(request, 'officer/companies/detail.html', context)
