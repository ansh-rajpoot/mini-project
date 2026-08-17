from django.db.models import Q
from students.models import StudentProfile


class OpportunityEligibilityService:
    @staticmethod
    def check_eligibility(student: StudentProfile, opportunity):
        """
        Comprehensive eligibility evaluation of a student for an opportunity.
        Returns a dict with is_eligible flag, met_criteria, and unmet_criteria.
        """
        met = []
        unmet = []

        # 1. Department / Branch Check
        eligible_depts = list(opportunity.eligible_departments.all())
        if eligible_depts:
            if student.department and student.department in eligible_depts:
                met.append(f"{student.department.code} branch eligible")
            else:
                dept_code = student.department.code if student.department else "Unassigned"
                allowed_codes = ", ".join([d.code for d in eligible_depts])
                unmet.append(f"Branch '{dept_code}' not eligible (Eligible: {allowed_codes})")
        else:
            met.append("Open to all engineering branches")

        # 2. CGPA Check
        if opportunity.min_cgpa > 0:
            if student.cgpa >= opportunity.min_cgpa:
                met.append(f"CGPA {student.cgpa:.2f} satisfies min requirement of {opportunity.min_cgpa:.2f}")
            else:
                unmet.append(f"CGPA {student.cgpa:.2f} is below required {opportunity.min_cgpa:.2f}")
        else:
            met.append("No minimum CGPA restriction")

        # 3. Backlog Check
        if student.active_backlogs <= opportunity.max_backlogs:
            met.append(f"{student.active_backlogs} active backlogs within allowed limit ({opportunity.max_backlogs})")
        else:
            unmet.append(f"{student.active_backlogs} active backlogs exceeds maximum {opportunity.max_backlogs} allowed")

        # 4. Batch / Graduation Year Check
        eligible_batches = list(opportunity.eligible_batches.all())
        if eligible_batches:
            if student.batch and student.batch in eligible_batches:
                met.append(f"{student.batch.name} eligible")
            else:
                batch_str = student.batch.name if student.batch else str(student.graduation_year)
                unmet.append(f"Batch ({batch_str}) not eligible")
        else:
            met.append("Open to current passing out batches")

        # 5. Skills Check (Informational for eligibility)
        req_skills = list(opportunity.required_skills.all())
        if req_skills:
            student_skill_ids = set(student.skills.values_list('id', flat=True))
            req_skill_ids = set(s.id for s in req_skills)
            matched_skill_count = len(student_skill_ids.intersection(req_skill_ids))
            
            if matched_skill_count > 0:
                met.append(f"{matched_skill_count}/{len(req_skills)} required skills matched")
            else:
                met.append(f"Skill match: 0/{len(req_skills)} (Can still apply if academic criteria met)")

        is_eligible = len(unmet) == 0

        return {
            'is_eligible': is_eligible,
            'met_criteria': met,
            'unmet_criteria': unmet,
            'status_label': 'Eligible' if is_eligible else 'Not Eligible',
            'badge_color': 'emerald' if is_eligible else 'rose',
        }

    @classmethod
    def get_eligible_students_qs(cls, opportunity):
        """
        Returns a filtered queryset of all student profiles eligible for this opportunity.
        """
        qs = StudentProfile.objects.filter(
            cgpa__gte=opportunity.min_cgpa,
            active_backlogs__lte=opportunity.max_backlogs
        )

        if opportunity.eligible_departments.exists():
            qs = qs.filter(department__in=opportunity.eligible_departments.all())

        if opportunity.eligible_batches.exists():
            qs = qs.filter(batch__in=opportunity.eligible_batches.all())

        return qs.distinct()


class SmartRecommendationService:
    @classmethod
    def calculate_match_score(cls, student: StudentProfile, opportunity):
        """
        Calculates a weighted multi-factor match score (0-100%) between a student and an opportunity.
        """
        eligibility = OpportunityEligibilityService.check_eligibility(student, opportunity)
        
        # Base eligibility gate penalty
        if not eligibility['is_eligible']:
            score = 25 # Low baseline score for non-eligible items
            reasons = eligibility['met_criteria']
            return {
                'score': score,
                'reasons': reasons,
                'eligibility': eligibility,
                'match_tier': 'Low Match'
            }

        score = 0
        reasons = []

        # Factor 1: Required Skills Match (40% weight)
        req_skills = list(opportunity.required_skills.all())
        if req_skills:
            student_skills = set(student.skills.values_list('name', flat=True))
            req_skill_names = set(s.name for s in req_skills)
            matched = student_skills.intersection(req_skill_names)
            ratio = len(matched) / len(req_skill_names)
            skill_score = int(ratio * 40)
            score += skill_score
            if matched:
                reasons.append(f"Skills matched: {', '.join(list(matched)[:4])}")
        else:
            score += 40
            reasons.append("General skills profile aligned")

        # Factor 2: Branch Suitability (20% weight)
        if opportunity.eligible_departments.exists():
            if student.department in opportunity.eligible_departments.all():
                score += 20
                reasons.append(f"Preferred branch: {student.department.code}")
        else:
            score += 20

        # Factor 3: CGPA Safety Margin (15% weight)
        if opportunity.min_cgpa > 0:
            margin = float(student.cgpa) - float(opportunity.min_cgpa)
            if margin >= 1.0:
                score += 15
                reasons.append(f"Strong academic record (CGPA {student.cgpa:.2f})")
            elif margin >= 0:
                score += 12
                reasons.append(f"Meets CGPA cutoff ({student.cgpa:.2f} >= {opportunity.min_cgpa:.2f})")
        else:
            score += 15

        # Factor 4: Preferred Role Match (15% weight)
        if student.preferred_roles:
            student_roles_lower = student.preferred_roles.lower()
            title_lower = opportunity.title.lower()
            if any(role.strip() in title_lower or title_lower in role.strip() for role in student_roles_lower.split(',') if role.strip()):
                score += 15
                reasons.append("Matches your target role preference")
            else:
                score += 5
        else:
            score += 10

        # Factor 5: Location Preference (10% weight)
        if student.preferred_locations:
            student_locs = [l.strip().lower() for l in student.preferred_locations.split(',') if l.strip()]
            opp_loc = opportunity.location.lower()
            if any(loc in opp_loc or 'remote' in opp_loc for loc in student_locs):
                score += 10
                reasons.append("Matches preferred work location")
            else:
                score += 4
        else:
            score += 8

        # Cap score at 100
        score = min(max(score, 10), 99)

        match_tier = 'Top Match' if score >= 85 else ('Strong Match' if score >= 70 else 'Good Match')

        return {
            'score': score,
            'reasons': reasons,
            'eligibility': eligibility,
            'match_tier': match_tier
        }

    @classmethod
    def get_recommendations_for_student(cls, student: StudentProfile, limit=6):
        """
        Retrieves top recommended opportunities for the student, ordered by match score.
        """
        from opportunities.models import Opportunity
        active_opps = Opportunity.objects.filter(is_published=True, is_closed=False).select_related('company')
        
        scored_list = []
        for opp in active_opps:
            analysis = cls.calculate_match_score(student, opp)
            opp.recommendation = analysis
            opp.match_score = analysis['score']
            opp.match_reasons = analysis['reasons']
            opp.eligibility = analysis['eligibility']
            scored_list.append(opp)

        scored_list.sort(key=lambda x: x.match_score, reverse=True)
        return scored_list[:limit]
