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
        job_match = JobProfileMatchService.calculate_job_match(student, opportunity)
        eligibility = job_match['eligibility']
        
        # Base eligibility gate penalty
        if not eligibility['is_eligible']:
            score = min(job_match['overall_match_pct'], 40)
            return {
                'score': score,
                'reasons': eligibility['met_criteria'],
                'eligibility': eligibility,
                'match_tier': 'Low Match',
                'job_match': job_match
            }

        score = job_match['overall_match_pct']
        reasons = []

        if job_match['matched_skills']:
            reasons.append(f"Skills matched: {', '.join(job_match['matched_skills'][:4])}")
        else:
            reasons.append("General skills profile aligned")

        if student.department and opportunity.eligible_departments.exists() and student.department in opportunity.eligible_departments.all():
            reasons.append(f"Preferred branch: {student.department.code}")

        if opportunity.min_cgpa > 0 and student.cgpa >= opportunity.min_cgpa:
            reasons.append(f"Meets CGPA cutoff ({student.cgpa:.2f} >= {opportunity.min_cgpa:.2f})")

        return {
            'score': score,
            'reasons': reasons,
            'eligibility': eligibility,
            'match_tier': job_match['match_tier'],
            'job_match': job_match
        }

    @classmethod
    def get_recommendations_for_student(cls, student: StudentProfile, limit=6):
        """
        Retrieves top recommended opportunities for the student, ordered by match score.
        """
        from opportunities.models import Opportunity
        active_opps = Opportunity.objects.filter(is_published=True, is_closed=False).select_related('company').prefetch_related('required_skills', 'eligible_departments')
        
        scored_list = []
        for opp in active_opps:
            analysis = cls.calculate_match_score(student, opp)
            opp.recommendation = analysis
            opp.match_score = analysis['score']
            opp.match_reasons = analysis['reasons']
            opp.eligibility = analysis['eligibility']
            opp.job_match = analysis.get('job_match')
            if opp.job_match:
                opp.matched_skills = opp.job_match.get('matched_skills', [])
                opp.missing_skills = opp.job_match.get('missing_skills', [])
                opp.skill_match_pct = opp.job_match.get('skill_match_pct', 0)
                opp.match_tier = opp.job_match.get('match_tier', 'Moderate Match')
                opp.badge_color = opp.job_match.get('badge_color', 'indigo')
            scored_list.append(opp)

        scored_list.sort(key=lambda x: x.match_score, reverse=True)
        return scored_list[:limit]


class JobProfileMatchService:
    @classmethod
    def calculate_job_match(cls, student: StudentProfile, opportunity, resume=None) -> dict:
        """
        Performs in-depth comparison between the student's resume (and skills) and a job profile.
        Returns % match, matched skills, missing skills, and tailored suggestions.
        """
        import re
        from students.services.resume_analyzer import ResumeAnalyzerService

        if resume is None:
            resume = student.primary_resume

        # 1. Gather resume skills and text
        resume_skill_names = set()
        resume_text = ""
        resume_meta = None

        if resume:
            resume_meta = {
                'id': resume.id,
                'filename': resume.original_filename,
                'ats_score': resume.ats_score or 0,
                'uploaded_at': resume.uploaded_at,
            }
            # If resume hasn't been parsed yet, run quick parse
            if not resume.extracted_skills and resume.file:
                try:
                    skills, analysis = ResumeAnalyzerService.analyze_resume(resume)
                    ResumeAnalyzerService.sync_skills_to_student_profile(student, skills)
                except Exception:
                    pass

            if resume.extracted_skills:
                resume_skill_names = set(s['name'].lower() for s in resume.extracted_skills)
            resume_text = (resume.extracted_text or "").lower()

        # Fallback to student's DB profile skills if no resume or empty extraction
        db_skills = set(student.skills.values_list('name', flat=True))
        for s in db_skills:
            resume_skill_names.add(s.lower())

        # 2. Gather Opportunity Requirements
        required_skills = list(opportunity.required_skills.all())
        req_skill_names = [s.name for s in required_skills]
        job_text = f"{opportunity.title} {opportunity.description} {opportunity.responsibilities}".lower()

        # Skill equivalency / family map for smarter tech stack matching
        SKILL_EQUIVALENCIES = {
            'sql': {'postgresql', 'mysql', 'sqlite', 'relational databases', 'oracle', 'sql'},
            'relational databases': {'postgresql', 'mysql', 'sqlite', 'sql'},
            'javascript': {'typescript', 'javascript', 'es6', 'react', 'next.js', 'vue.js', 'node.js'},
            'typescript': {'javascript', 'typescript'},
            'c++': {'c', 'c++'},
            'c': {'c++', 'c'},
            'html': {'html', 'css', 'web development'},
            'css': {'tailwind css', 'bootstrap', 'css'},
            'machine learning': {'deep learning', 'pytorch', 'tensorflow', 'scikit-learn', 'cnn', 'nlp'},
            'deep learning': {'machine learning', 'pytorch', 'tensorflow', 'cnn'},
        }

        matched_skills = []
        missing_skills = []

        for req in req_skill_names:
            req_lower = req.lower()
            # Direct match
            is_matched = (
                req_lower in resume_skill_names
                or (resume_text and bool(re.search(r'\b' + re.escape(req_lower) + r'\b', resume_text)))
            )

            # Equivalency / tech stack overlap match
            if not is_matched and req_lower in SKILL_EQUIVALENCIES:
                fam = SKILL_EQUIVALENCIES[req_lower]
                if any(f in resume_skill_names for f in fam):
                    is_matched = True

            if is_matched:
                matched_skills.append(req)
            else:
                missing_skills.append(req)

        # 3. Calculate Skill Match %
        if req_skill_names:
            skill_match_pct = int((len(matched_skills) / len(req_skill_names)) * 100)
        else:
            # If no explicit skills tagged, check general overlap
            skill_match_pct = 85

        # 4. Calculate Description / Keyword Match %
        # Tokenize job technical keywords
        job_words = set(re.findall(r'[a-zA-Z\+\#]{3,}', job_text))
        stop_words = {'the', 'and', 'for', 'with', 'that', 'this', 'from', 'have', 'will', 'are', 'you', 'our', 'all', 'your', 'working', 'responsibilities', 'qualifications', 'requirements', 'about', 'company', 'candidate', 'experience', 'knowledge'}
        job_keywords = {w for w in job_words if w not in stop_words and len(w) > 3}

        if job_keywords and resume_text:
            resume_words = set(re.findall(r'[a-zA-Z\+\#]{3,}', resume_text))
            keyword_overlap = len(job_keywords.intersection(resume_words))
            keyword_match_pct = min(int((keyword_overlap / min(len(job_keywords), 25)) * 100), 100)
        else:
            keyword_match_pct = skill_match_pct

        # 5. Check Academic Eligibility
        eligibility = OpportunityEligibilityService.check_eligibility(student, opportunity)

        # 6. Compute Overall Composite % Match
        if eligibility['is_eligible']:
            composite_score = int((skill_match_pct * 0.60) + (keyword_match_pct * 0.20) + 20)
            # Add CGPA bonus if well above cutoff
            if opportunity.min_cgpa > 0 and (float(student.cgpa) - float(opportunity.min_cgpa)) >= 1.0:
                composite_score += 5
        else:
            composite_score = min(int(skill_match_pct * 0.4), 38)

        overall_match_pct = min(max(composite_score, 15), 98)

        # 7. Generate Targeted Tailoring Suggestions
        recommendations = []
        if missing_skills:
            missing_preview = ", ".join(missing_skills[:3])
            recommendations.append(f"Add projects or coursework demonstrating '{missing_preview}' to increase role compatibility")
        if resume_meta and resume_meta.get('ats_score', 0) < 75:
            recommendations.append("Enhance your resume's ATS score with quantified impact statements (e.g., % speedup, user metrics)")
        if not student.github_url and ('software' in opportunity.title.lower() or 'developer' in opportunity.title.lower()):
            recommendations.append("Attach your GitHub profile link to showcase public code repositories to recruiters")
        if not recommendations:
            recommendations.append("Excellent alignment with role requirements! Highlight your flagship project in the interview")

        # 8. Match Tier
        if overall_match_pct >= 80:
            match_tier = 'Top Match'
            badge_color = 'emerald'
        elif overall_match_pct >= 65:
            match_tier = 'Strong Match'
            badge_color = 'indigo'
        elif overall_match_pct >= 50:
            match_tier = 'Moderate Match'
            badge_color = 'blue'
        else:
            match_tier = 'Low Match'
            badge_color = 'slate'

        # Extra skills from resume not specifically required
        extra_skills = [s for s in resume_skill_names if s.title() not in matched_skills][:8]

        return {
            'overall_match_pct': overall_match_pct,
            'skill_match_pct': skill_match_pct,
            'keyword_match_pct': keyword_match_pct,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'matched_skills_count': len(matched_skills),
            'required_skills_count': len(req_skill_names),
            'extra_skills': [s.title() for s in extra_skills],
            'match_tier': match_tier,
            'badge_color': badge_color,
            'recommendations': recommendations,
            'eligibility': eligibility,
            'resume': resume_meta,
            'has_resume': resume is not None,
        }
