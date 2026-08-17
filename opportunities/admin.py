from django.contrib import admin
from .models import Opportunity, SavedOpportunity


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'job_type', 'salary_or_stipend', 'min_cgpa', 'application_deadline', 'is_published', 'is_closed')
    list_filter = ('job_type', 'work_mode', 'is_published', 'is_closed', 'company')
    search_fields = ('title', 'company__name', 'location', 'description')
    filter_horizontal = ('eligible_departments', 'eligible_batches', 'required_skills')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(SavedOpportunity)
class SavedOpportunityAdmin(admin.ModelAdmin):
    list_display = ('student', 'opportunity', 'saved_at')
