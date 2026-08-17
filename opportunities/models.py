from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from companies.models import Company
from students.models import Department, Batch, Skill, StudentProfile


class Opportunity(models.Model):
    class JobType(models.TextChoices):
        FULL_TIME = 'FULL_TIME', 'Full-time Placement'
        INTERNSHIP = 'INTERNSHIP', 'Internship'
        INTERN_TO_FTE = 'INTERN_TO_FTE', 'Internship + PPO (FTE)'

    class WorkMode(models.TextChoices):
        ON_SITE = 'ON_SITE', 'On-Site'
        REMOTE = 'REMOTE', 'Remote'
        HYBRID = 'HYBRID', 'Hybrid'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='opportunities')
    title = models.CharField('Role / Position Title', max_length=150)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    job_type = models.CharField('Opportunity Type', max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    work_mode = models.CharField('Work Mode', max_length=20, choices=WorkMode.choices, default=WorkMode.ON_SITE)
    location = models.CharField('Location', max_length=150, default='Pan India')
    
    # Financials
    salary_or_stipend = models.CharField('CTC / Stipend Display', max_length=100, help_text="e.g. ₹12.0 LPA or ₹45,000 / month")
    package_numeric = models.DecimalField('Base Numeric CTC / Stipend (LPA)', max_digits=6, decimal_places=2, default=0.0)
    openings_count = models.PositiveIntegerField('Number of Openings', default=1)
    
    # Job Details
    description = models.TextField('Job Description')
    responsibilities = models.TextField('Key Responsibilities', blank=True)
    selection_process = models.TextField('Selection Process Rounds', blank=True, help_text="e.g. 1. Online Test -> 2. Tech Interview -> 3. HR")
    
    # Eligibility Criteria
    eligible_departments = models.ManyToManyField(Department, related_name='opportunities', blank=True)
    min_cgpa = models.DecimalField('Minimum CGPA', max_digits=4, decimal_places=2, default=6.0)
    max_backlogs = models.PositiveIntegerField('Maximum Allowed Backlogs', default=0)
    eligible_batches = models.ManyToManyField(Batch, related_name='opportunities', blank=True)
    required_skills = models.ManyToManyField(Skill, related_name='opportunities', blank=True)
    
    # Deadlines & External Links
    application_deadline = models.DateTimeField('Application Deadline')
    external_apply_url = models.URLField('External Application Link (Optional)', blank=True, help_text="Provide if applying directly on company portal")
    is_external = models.BooleanField('External Application Only', default=False)
    
    # Status
    is_published = models.BooleanField('Published', default=True)
    is_closed = models.BooleanField('Closed / Completed', default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_opportunities')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Opportunities'

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.company.name}-{self.title}")
            unique_slug = base_slug
            num = 1
            while Opportunity.objects.filter(slug=unique_slug).exclude(pk=self.pk).exists():
                unique_slug = f"{base_slug}-{num}"
                num += 1
            self.slug = unique_slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} at {self.company.name}"

    @property
    def is_active(self):
        return self.is_published and not self.is_closed and (self.application_deadline >= timezone.now())

    @property
    def days_left(self):
        if not self.application_deadline:
            return 0
        diff = (self.application_deadline - timezone.now()).days
        return max(0, diff)

    @property
    def total_applications_count(self):
        return self.applications.count()


class SavedOpportunity(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='saved_opportunities')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name='saved_by')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'opportunity')
        ordering = ['-saved_at']

    def __str__(self):
        return f"{self.student.user.full_name} saved {self.opportunity.title}"
