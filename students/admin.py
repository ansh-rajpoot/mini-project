from django.contrib import admin
from .models import Department, Batch, Skill, StudentProfile, StudentSkill, Resume, Project, Certification, InternshipExperience


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'hod_name', 'created_at')
    search_fields = ('code', 'name', 'hod_name')


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ('year', 'name', 'is_active')
    list_filter = ('is_active', 'year')


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)


class StudentSkillInline(admin.TabularInline):
    model = StudentSkill
    extra = 1


class ResumeInline(admin.TabularInline):
    model = Resume
    extra = 0


class ProjectInline(admin.StackedInline):
    model = Project
    extra = 0


class CertificationInline(admin.StackedInline):
    model = Certification
    extra = 0


class InternshipExperienceInline(admin.StackedInline):
    model = InternshipExperience
    extra = 0


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('roll_number', 'user_full_name', 'department', 'batch', 'cgpa', 'active_backlogs', 'placement_status')
    list_filter = ('department', 'batch', 'placement_status', 'gender')
    search_fields = ('roll_number', 'user__full_name', 'user__email')
    inlines = [StudentSkillInline, ResumeInline, ProjectInline, CertificationInline, InternshipExperienceInline]

    def user_full_name(self, obj):
        return obj.user.full_name
    user_full_name.short_description = 'Full Name'
