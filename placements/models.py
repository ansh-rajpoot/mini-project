from django.db import models
from django.conf import settings
from django.utils import timezone
from students.models import StudentProfile
from companies.models import Company
from opportunities.models import Opportunity


class PlacementRecord(models.Model):
    class PlacementType(models.TextChoices):
        FULL_TIME = 'FULL_TIME', 'Full-time Placement'
        INTERNSHIP = 'INTERNSHIP', 'Internship'
        PPO = 'PPO', 'Pre-Placement Offer (PPO)'

    class VerificationStatus(models.TextChoices):
        VERIFIED = 'VERIFIED', 'Verified'
        PENDING = 'PENDING', 'Pending Verification'
        REJECTED = 'REJECTED', 'Rejected'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='placements')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='placements')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.SET_NULL, null=True, blank=True, related_name='placements')
    
    role = models.CharField('Designation / Role Offered', max_length=150)
    package_lpa = models.DecimalField('Offered Package (LPA / Stipend in Thousands)', max_digits=6, decimal_places=2)
    placement_type = models.CharField('Offer Type', max_length=20, choices=PlacementType.choices, default=PlacementType.FULL_TIME)
    offer_date = models.DateField('Offer Letter Date', default=timezone.now)
    joining_date = models.DateField('Tentative Joining Date', null=True, blank=True)
    offer_letter = models.FileField(upload_to='offer_letters/', null=True, blank=True)
    
    verification_status = models.CharField(
        'Verification Status', 
        max_length=20, 
        choices=VerificationStatus.choices, 
        default=VerificationStatus.VERIFIED
    )
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_placements')
    verified_at = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField('Placement Cell Remarks', blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-package_lpa', '-offer_date']
        verbose_name = 'Placement Record'
        verbose_name_plural = 'Placement Records'

    def __str__(self):
        return f"{self.student.user.full_name} placed at {self.company.name} (₹{self.package_lpa} LPA)"

    def verify(self, officer_user, status='VERIFIED', remarks=''):
        self.verification_status = status
        self.verified_by = officer_user
        self.verified_at = timezone.now()
        if remarks:
            self.remarks = remarks
        self.save()

        # Update student profile placement status automatically
        if status == self.VerificationStatus.VERIFIED:
            if self.placement_type == self.PlacementType.INTERNSHIP:
                if self.student.placement_status != StudentProfile.PlacementStatus.PLACED:
                    self.student.placement_status = StudentProfile.PlacementStatus.INTERNING
            else:
                self.student.placement_status = StudentProfile.PlacementStatus.PLACED
            self.student.save()
