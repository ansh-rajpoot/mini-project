from django.db.models import Count, Avg, Max, Q
from django.utils import timezone
from datetime import timedelta
from students.models import StudentProfile, Department, Batch, Skill
from companies.models import Company
from opportunities.models import Opportunity
from applications.models import Application
from placements.models import PlacementRecord


class AnalyticsService:
    @classmethod
    def get_officer_dashboard_metrics(cls, batch_id=None, department_id=None):
        """
        Calculates all high-level KPI cards and aggregated metrics for the placement cell dashboard.
        """
        student_qs = StudentProfile.objects.all()
        if batch_id:
            student_qs = student_qs.filter(batch_id=batch_id)
        if department_id:
            student_qs = student_qs.filter(department_id=department_id)

        total_students = student_qs.count() or 1 # avoid zero div
        placed_students = student_qs.filter(placement_status=StudentProfile.PlacementStatus.PLACED).count()
        interning_students = student_qs.filter(placement_status=StudentProfile.PlacementStatus.INTERNING).count()
        seeking_students = student_qs.filter(placement_status=StudentProfile.PlacementStatus.SEEKING).count()
        higher_studies = student_qs.filter(placement_status=StudentProfile.PlacementStatus.HIGHER_STUDIES).count()

        placement_rate = round((placed_students / total_students) * 100, 1)
        target_rate = 65.0
        progress_toward_target = min(round((placement_rate / target_rate) * 100, 1), 100.0)

        # Company & Opportunity metrics
        active_companies = Company.objects.filter(is_active=True).count()
        active_opportunities = Opportunity.objects.filter(is_published=True, is_closed=False).count()
        
        # Applications
        total_applications = Application.objects.count()
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_applications = Application.objects.filter(applied_at__gte=thirty_days_ago).count()

        # Packages
        verified_placements = PlacementRecord.objects.filter(verification_status=PlacementRecord.VerificationStatus.VERIFIED)
        if batch_id:
            verified_placements = verified_placements.filter(student__batch_id=batch_id)
        if department_id:
            verified_placements = verified_placements.filter(student__department_id=department_id)

        avg_package = verified_placements.aggregate(avg=Avg('package_lpa'))['avg'] or 0.0
        highest_package = verified_placements.aggregate(max=Max('package_lpa'))['max'] or 0.0

        # Department Rankings
        departments = Department.objects.all()
        dept_rankings = []
        for d in departments:
            d_total = StudentProfile.objects.filter(department=d).count()
            d_placed = StudentProfile.objects.filter(department=d, placement_status=StudentProfile.PlacementStatus.PLACED).count()
            rate = round((d_placed / d_total * 100), 1) if d_total > 0 else 0
            dept_rankings.append({
                'id': d.id,
                'code': d.code,
                'name': d.name,
                'total': d_total,
                'placed': d_placed,
                'rate': rate
            })
        dept_rankings.sort(key=lambda x: x['rate'], reverse=True)

        return {
            'total_students': total_students if student_qs.count() > 0 else 0,
            'placed_students': placed_students,
            'interning_students': interning_students,
            'seeking_students': seeking_students,
            'higher_studies': higher_studies,
            'placement_rate': placement_rate,
            'target_rate': target_rate,
            'progress_toward_target': progress_toward_target,
            'active_companies': active_companies,
            'active_opportunities': active_opportunities,
            'total_applications': total_applications,
            'recent_applications': recent_applications,
            'avg_package': round(float(avg_package), 2),
            'highest_package': round(float(highest_package), 2),
            'dept_rankings': dept_rankings,
        }

    @classmethod
    def get_chart_data(cls):
        """
        Aggregates ready-to-render JSON data structures for Chart.js on officer dashboard.
        """
        # 1. Department Placement Rate
        departments = Department.objects.all()
        dept_labels = []
        dept_rates = []
        dept_totals = []
        dept_placed = []
        for d in departments:
            total = StudentProfile.objects.filter(department=d).count()
            placed = StudentProfile.objects.filter(department=d, placement_status=StudentProfile.PlacementStatus.PLACED).count()
            rate = round((placed / total * 100), 1) if total > 0 else 0
            dept_labels.append(d.code)
            dept_rates.append(rate)
            dept_totals.append(total)
            dept_placed.append(placed)

        # 2. Batch Trend
        batches = Batch.objects.all().order_by('year')
        batch_labels = []
        batch_placed_counts = []
        batch_avg_packages = []
        for b in batches:
            b_placed = StudentProfile.objects.filter(batch=b, placement_status=StudentProfile.PlacementStatus.PLACED).count()
            b_avg = PlacementRecord.objects.filter(student__batch=b, verification_status='VERIFIED').aggregate(avg=Avg('package_lpa'))['avg'] or 0
            batch_labels.append(b.name)
            batch_placed_counts.append(b_placed)
            batch_avg_packages.append(round(float(b_avg), 1))

        # 3. Status Distribution Doughnut
        status_data = {
            'Placed': StudentProfile.objects.filter(placement_status=StudentProfile.PlacementStatus.PLACED).count(),
            'Interning': StudentProfile.objects.filter(placement_status=StudentProfile.PlacementStatus.INTERNING).count(),
            'Actively Seeking': StudentProfile.objects.filter(placement_status=StudentProfile.PlacementStatus.SEEKING).count(),
            'Higher Studies / Other': StudentProfile.objects.filter(placement_status__in=[
                StudentProfile.PlacementStatus.HIGHER_STUDIES,
                StudentProfile.PlacementStatus.OPTED_OUT
            ]).count(),
        }

        # 4. Top Recruiters
        top_companies = PlacementRecord.objects.filter(verification_status='VERIFIED').values('company__name').annotate(
            hires=Count('id'),
            avg_pkg=Avg('package_lpa')
        ).order_by('-hires')[:6]

        recruiter_labels = [c['company__name'] for c in top_companies]
        recruiter_hires = [c['hires'] for c in top_companies]
        recruiter_avg_pkgs = [round(float(c['avg_pkg']), 1) for c in top_companies]

        # 5. In-Demand Skills
        top_skills = Skill.objects.annotate(
            opp_count=Count('opportunities')
        ).filter(opp_count__gt=0).order_by('-opp_count')[:8]
        
        skill_labels = [s.name for s in top_skills]
        skill_counts = [s.opp_count for s in top_skills]

        # 6. Application Funnel
        total_students_pool = StudentProfile.objects.count()
        applied_count = Application.objects.count()
        shortlisted_count = Application.objects.filter(status__in=['SHORTLISTED', 'TECH_INTERVIEW', 'HR_INTERVIEW', 'SELECTED']).count()
        interview_count = Application.objects.filter(status__in=['TECH_INTERVIEW', 'HR_INTERVIEW', 'SELECTED']).count()
        selected_count = Application.objects.filter(status='SELECTED').count()

        funnel_labels = ['Total Students', 'Applied', 'Shortlisted', 'Interviews', 'Offers / Selected']
        funnel_values = [total_students_pool, applied_count, shortlisted_count, interview_count, selected_count]

        return {
            'department_chart': {
                'labels': dept_labels,
                'rates': dept_rates,
                'placed': dept_placed,
                'totals': dept_totals,
            },
            'batch_chart': {
                'labels': batch_labels,
                'placed': batch_placed_counts,
                'avg_packages': batch_avg_packages,
            },
            'status_chart': {
                'labels': list(status_data.keys()),
                'values': list(status_data.values()),
            },
            'recruiters_chart': {
                'labels': recruiter_labels,
                'hires': recruiter_hires,
                'avg_pkgs': recruiter_avg_pkgs,
            },
            'skills_chart': {
                'labels': skill_labels,
                'values': skill_counts,
            },
            'funnel_chart': {
                'labels': funnel_labels,
                'values': funnel_values,
            }
        }
