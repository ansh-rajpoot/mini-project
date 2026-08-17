from django.db import models
from django.utils.text import slugify
from django.db.models import Avg, Max, Count


class Company(models.Model):
    class Tier(models.TextChoices):
        SUPER_DREAM = 'SUPER_DREAM', 'Super Dream (> 15 LPA)'
        DREAM = 'DREAM', 'Dream (8 - 15 LPA)'
        CORE = 'CORE', 'Core Engineering'
        MASS = 'MASS', 'Mass Recruiter'

    name = models.CharField('Company Name', max_length=150, unique=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    website = models.URLField('Website', blank=True)
    industry = models.CharField('Industry', max_length=100, default='Technology')
    description = models.TextField('Company Overview', blank=True)
    tier = models.CharField('Recruitment Tier', max_length=20, choices=Tier.choices, default=Tier.DREAM)
    headquarters = models.CharField('Headquarters', max_length=100, blank=True)
    contact_person = models.CharField('HR / Contact Person', max_length=100, blank=True)
    contact_email = models.EmailField('Contact Email', blank=True)
    contact_phone = models.CharField('Contact Phone', max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Companies'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def logo_url(self):
        if self.logo and hasattr(self.logo, 'url'):
            return self.logo.url
        name_clean = '+'.join(self.name.split())
        return f"https://ui-avatars.com/api/?name={name_clean}&background=1e293b&color=38bdf8&bold=true"

    def get_stats(self):
        # We query related placements and opportunities
        placements = self.placements.filter(verification_status='VERIFIED')
        active_opps = self.opportunities.filter(is_published=True, is_closed=False).count()
        placed_count = placements.count()
        avg_pkg = placements.aggregate(avg=Avg('package_lpa'))['avg'] or 0.0
        max_pkg = placements.aggregate(max=Max('package_lpa'))['max'] or 0.0
        
        return {
            'active_opportunities': active_opps,
            'students_placed': placed_count,
            'avg_package': round(float(avg_pkg), 2),
            'highest_package': round(float(max_pkg), 2)
        }
