import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import Q
from accounts.decorators import officer_required
from .models import PlacementRecord
from .forms import PlacementRecordForm
from students.models import Department, Batch, StudentProfile
from companies.models import Company
from notifications.services import NotificationService


@officer_required
def officer_placements_list(request):
    query = request.GET.get('q', '').strip()
    dept_filter = request.GET.get('dept', '').strip()
    batch_filter = request.GET.get('batch', '').strip()
    status_filter = request.GET.get('status', '').strip()
    company_filter = request.GET.get('company', '').strip()
    export = request.GET.get('export', '')

    placements = PlacementRecord.objects.all().select_related(
        'student__user', 'student__department', 'student__batch', 'company', 'opportunity'
    ).order_by('-package_lpa')

    if query:
        placements = placements.filter(
            Q(student__user__full_name__icontains=query) |
            Q(student__roll_number__icontains=query) |
            Q(role__icontains=query) |
            Q(company__name__icontains=query)
        )
    if dept_filter:
        placements = placements.filter(student__department__code=dept_filter)
    if batch_filter:
        placements = placements.filter(student__batch_id=batch_filter)
    if status_filter:
        placements = placements.filter(verification_status=status_filter)
    if company_filter:
        placements = placements.filter(company_id=company_filter)

    # CSV Export option
    if export == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="campustrack_placement_records.csv"'
        writer = csv.writer(response)
        writer.writerow(['Student Name', 'Roll Number', 'Department', 'Batch', 'CGPA', 'Company', 'Role', 'Package (LPA)', 'Offer Date', 'Verification Status'])
        for p in placements:
            writer.writerow([
                p.student.user.full_name,
                p.student.roll_number,
                p.student.department.code if p.student.department else '',
                p.student.batch.name if p.student.batch else '',
                p.student.cgpa,
                p.company.name,
                p.role,
                p.package_lpa,
                p.offer_date,
                p.get_verification_status_display(),
            ])
        return response

    departments = Department.objects.all()
    batches = Batch.objects.all()
    companies = Company.objects.all()

    context = {
        'placements': placements,
        'query': query,
        'dept_filter': dept_filter,
        'batch_filter': batch_filter,
        'status_filter': status_filter,
        'company_filter': company_filter,
        'departments': departments,
        'batches': batches,
        'companies': companies,
        'status_choices': PlacementRecord.VerificationStatus.choices,
        'total_count': placements.count(),
    }
    return render(request, 'officer/placements/list.html', context)


@officer_required
def officer_placement_create(request):
    if request.method == 'POST':
        form = PlacementRecordForm(request.POST, request.FILES)
        if form.is_valid():
            record = form.save(commit=False)
            if record.verification_status == PlacementRecord.VerificationStatus.VERIFIED:
                record.verified_by = request.user
            record.save()

            # Update student placement status
            if record.verification_status == PlacementRecord.VerificationStatus.VERIFIED:
                record.verify(request.user)
                NotificationService.notify_placement_verified(record)

            messages.success(request, f"Placement record for {record.student.user.full_name} created successfully!")
            return redirect('placements:officer_list')
    else:
        form = PlacementRecordForm()

    return render(request, 'officer/placements/form.html', {'form': form, 'title': 'Add Student Placement Record'})


@officer_required
def officer_placement_verify(request, pk):
    record = get_object_or_404(PlacementRecord, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action', 'VERIFIED')
        remarks = request.POST.get('remarks', '')
        
        if action == 'VERIFIED':
            record.verify(request.user, status='VERIFIED', remarks=remarks)
            NotificationService.notify_placement_verified(record)
            messages.success(request, f"Placement offer for {record.student.user.full_name} at {record.company.name} is now VERIFIED.")
        elif action == 'REJECTED':
            record.verify(request.user, status='REJECTED', remarks=remarks)
            messages.warning(request, f"Placement offer marked as REJECTED.")

    return redirect('placements:officer_list')
