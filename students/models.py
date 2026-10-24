from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Department(models.Model):
    code = models.CharField('Department Code', max_length=10, unique=True)
    name = models.CharField('Department Name', max_length=100)
    hod_name = models.CharField('HOD Name', max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class Batch(models.Model):
    year = models.IntegerField('Graduation Year', unique=True)
    name = models.CharField('Batch Name', max_length=50)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-year']

    def __str__(self):
        return self.name or f"Batch of {self.year}"


class Skill(models.Model):
    class Category(models.TextChoices):
        PROGRAMMING = 'PROGRAMMING', 'Programming Languages'
        WEB_DEV = 'WEB_DEV', 'Web Development'
        DATABASE = 'DATABASE', 'Databases & Storage'
        CLOUD = 'CLOUD', 'Cloud & DevOps'
        AI_DATA = 'AI_DATA', 'AI / Data Science'
        CORE = 'CORE', 'Core Engineering'
        OTHER = 'OTHER', 'Other Skills'

    name = models.CharField('Skill Name', max_length=100, unique=True)
    category = models.CharField('Category', max_length=30, choices=Category.choices, default=Category.PROGRAMMING)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class StudentProfile(models.Model):
    class PlacementStatus(models.TextChoices):
        SEEKING = 'SEEKING', 'Actively Looking'
        INTERNING = 'INTERNING', 'Interning'
        PLACED = 'PLACED', 'Placed'
        HIGHER_STUDIES = 'HIGHER_STUDIES', 'Higher Studies'
        OPTED_OUT = 'OPTED_OUT', 'Opted Out'

    class Gender(models.TextChoices):
        MALE = 'MALE', 'Male'
        FEMALE = 'FEMALE', 'Female'
        OTHER = 'OTHER', 'Other'
        PREFER_NOT_TO_SAY = 'PREFER_NOT_TO_SAY', 'Prefer not to say'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    roll_number = models.CharField('Roll / Student ID', max_length=30, unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='students')
    batch = models.ForeignKey(Batch, on_delete=models.SET_NULL, null=True, related_name='students')
    cgpa = models.DecimalField(
        'CGPA', 
        max_digits=4, 
        decimal_places=2, 
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)]
    )
    active_backlogs = models.PositiveIntegerField('Active Backlogs', default=0)
    gender = models.CharField('Gender', max_length=20, choices=Gender.choices, default=Gender.PREFER_NOT_TO_SAY)
    graduation_year = models.IntegerField('Graduation Year', default=2026)
    placement_status = models.CharField(
        'Placement Status', 
        max_length=25, 
        choices=PlacementStatus.choices, 
        default=PlacementStatus.SEEKING
    )
    skills = models.ManyToManyField(Skill, through='StudentSkill', related_name='students', blank=True)
    preferred_roles = models.CharField('Preferred Roles', max_length=255, blank=True, help_text="e.g. Software Engineer, Full Stack, Data Analyst")
    preferred_locations = models.CharField('Preferred Locations', max_length=255, blank=True, help_text="e.g. Bangalore, Hyderabad, Pune, Remote")
    
    # Social / Professional Links
    linkedin_url = models.URLField('LinkedIn URL', blank=True)
    github_url = models.URLField('GitHub URL', blank=True)
    portfolio_url = models.URLField('Portfolio URL', blank=True)
    leetcode_url = models.URLField('LeetCode URL', blank=True)
    bio = models.TextField('About / Bio', blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll_number']

    def __str__(self):
        return f"{self.user.full_name} ({self.roll_number})"

    @property
    def primary_resume(self):
        return self.resumes.filter(is_primary=True).first() or self.resumes.first()

    def calculate_completion(self):
        """
        Calculate profile completeness score (0-100) and actionable suggestions.
        """
        score = 0
        total_weight = 100
        suggestions = []

        # Basic Info & Academic (40%)
        if self.user.full_name and self.roll_number and self.department and self.batch:
            score += 25
        else:
            suggestions.append("Complete your basic academic and department details")

        if self.cgpa > 0:
            score += 15
        else:
            suggestions.append("Enter your current aggregate CGPA")

        # Resume (20%)
        if self.resumes.exists():
            score += 20
        else:
            suggestions.append("Upload your latest professional resume (PDF)")

        # Skills (15%)
        skills_count = self.studentskill_set.count()
        if skills_count >= 3:
            score += 15
        elif skills_count > 0:
            score += 8
            suggestions.append(f"Add at least 3 key technical skills (currently {skills_count})")
        else:
            suggestions.append("Add your key programming and technical skills")

        # Social & Professional Links (10%)
        links_score = 0
        if self.linkedin_url:
            links_score += 4
        if self.github_url:
            links_score += 3
        if self.portfolio_url or self.leetcode_url:
            links_score += 3
        
        score += links_score
        if not self.github_url:
            suggestions.append("Link your GitHub profile")
        if not self.linkedin_url:
            suggestions.append("Link your LinkedIn profile")

        # Projects / Certifications / Internships (15%)
        portfolio_items = 0
        if self.projects.exists():
            portfolio_items += 6
        if self.certifications.exists():
            portfolio_items += 5
        if self.internships.exists() or self.bio:
            portfolio_items += 4
        
        score += portfolio_items
        if not self.projects.exists():
            suggestions.append("Add at least one flagship project")
        if not self.certifications.exists():
            suggestions.append("Add your certifications and credentials")

        percentage = min(score, 100)
        return {
            'percentage': percentage,
            'suggestions': suggestions[:3], # Top 3 suggestions
            'all_suggestions': suggestions,
            'color': 'emerald' if percentage >= 80 else ('blue' if percentage >= 60 else 'amber')
        }


class StudentSkill(models.Model):
    class Proficiency(models.TextChoices):
        BEGINNER = 'BEGINNER', 'Beginner'
        INTERMEDIATE = 'INTERMEDIATE', 'Intermediate'
        ADVANCED = 'ADVANCED', 'Advanced'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    proficiency = models.CharField(max_length=20, choices=Proficiency.choices, default=Proficiency.INTERMEDIATE)

    class Meta:
        unique_together = ('student', 'skill')

    def __str__(self):
        return f"{self.student.user.full_name} - {self.skill.name} ({self.get_proficiency_display()})"


class Resume(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to='resumes/')
    original_filename = models.CharField(max_length=255)
    is_primary = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    # Resume Analyzer Extracted Data
    extracted_text = models.TextField('Extracted Raw Text', blank=True, default='')
    extracted_skills = models.JSONField('Extracted Skills', default=list, blank=True)
    skills_count = models.PositiveIntegerField('Extracted Skills Count', default=0)
    ats_score = models.PositiveIntegerField('ATS Readiness Score (0-100)', default=0)
    analysis_summary = models.JSONField('Analysis Breakdown & Insights', default=dict, blank=True)
    parsed_at = models.DateTimeField('Last Analyzed At', null=True, blank=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.student.user.full_name} Resume ({self.original_filename})"

    def save(self, *args, **kwargs):
        if self.is_primary:
            # Set other resumes of this student to is_primary=False
            Resume.objects.filter(student=self.student).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)


class Project(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField('Project Title', max_length=150)
    description = models.TextField('Description')
    tech_stack = models.CharField('Technologies Used', max_length=255, help_text="e.g. React, Django, PostgreSQL, Redis")
    repo_url = models.URLField('Source Code URL', blank=True)
    live_url = models.URLField('Live Demo URL', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.student.user.full_name})"


class Certification(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='certifications')
    title = models.CharField('Certificate Name', max_length=150)
    issuing_organization = models.CharField('Issuing Organization', max_length=150)
    issue_date = models.DateField('Issue Date', null=True, blank=True)
    credential_id = models.CharField('Credential ID', max_length=100, blank=True)
    credential_url = models.URLField('Credential URL', blank=True)

    class Meta:
        ordering = ['-issue_date']

    def __str__(self):
        return f"{self.title} - {self.issuing_organization}"


class InternshipExperience(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='internships')
    company_name = models.CharField('Company Name', max_length=150)
    role = models.CharField('Role / Designation', max_length=150)
    location = models.CharField('Location', max_length=100, blank=True)
    start_date = models.DateField('Start Date')
    end_date = models.DateField('End Date', null=True, blank=True)
    is_current = models.BooleanField('Currently Working', default=False)
    description = models.TextField('Responsibilities & Learnings', blank=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.role} at {self.company_name}"
