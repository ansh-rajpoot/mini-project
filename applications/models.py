from django.db import models
from django.conf import settings
from students.models import StudentProfile, Resume
from opportunities.models import Opportunity


class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = 'APPLIED', 'Applied'
        ASSESSMENT = 'ASSESSMENT', 'Online Assessment'
        SHORTLISTED = 'SHORTLISTED', 'Shortlisted'
        TECH_INTERVIEW = 'TECH_INTERVIEW', 'Technical Interview'
        HR_INTERVIEW = 'HR_INTERVIEW', 'HR Interview'
        SELECTED = 'SELECTED', 'Selected / Offered'
        REJECTED = 'REJECTED', 'Not Selected'
        WITHDRAWN = 'WITHDRAWN', 'Withdrawn'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='applications')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField('Application Status', max_length=25, choices=Status.choices, default=Status.APPLIED)
    resume_used = models.ForeignKey(Resume, on_delete=models.SET_NULL, null=True, blank=True, related_name='applications')
    stage_notes = models.TextField('Officer Notes / Feedback', blank=True)
    interview_scheduled_at = models.DateTimeField('Scheduled Interview', null=True, blank=True)
    interview_link_or_venue = models.CharField('Interview Venue / Meeting Link', max_length=255, blank=True)
    is_external_application = models.BooleanField('Applied Externally', default=False)
    
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'opportunity')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.student.user.full_name} -> {self.opportunity.title} ({self.get_status_display()})"

    @property
    def stage_index(self):
        """Returns 1-indexed stage sequence for progress bar"""
        stage_order = [
            self.Status.APPLIED,
            self.Status.ASSESSMENT,
            self.Status.SHORTLISTED,
            self.Status.TECH_INTERVIEW,
            self.Status.HR_INTERVIEW,
            self.Status.SELECTED,
        ]
        if self.status in stage_order:
            return stage_order.index(self.status) + 1
        elif self.status == self.Status.REJECTED:
            return 0
        elif self.status == self.Status.WITHDRAWN:
            return -1
        return 1

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        old_status = None
        if not is_new:
            orig = Application.objects.get(pk=self.pk)
            old_status = orig.status

        super().save(*args, **kwargs)

        # Automatically create timeline event if status changed or new
        if is_new:
            ApplicationTimeline.objects.create(
                application=self,
                status=self.status,
                title="Application Submitted",
                note="Student applied for this opportunity via CampusTrack."
            )
        elif old_status != self.status:
            ApplicationTimeline.objects.create(
                application=self,
                status=self.status,
                title=f"Stage Updated: {self.get_status_display()}",
                note=self.stage_notes or f"Application moved to {self.get_status_display()} stage."
            )


class ApplicationTimeline(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='timeline')
    status = models.CharField(max_length=25)
    title = models.CharField(max_length=150)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.application} - {self.title} at {self.created_at.strftime('%d %b %Y')}"
