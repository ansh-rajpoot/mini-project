from django.contrib import admin
from .models import Application, ApplicationTimeline


class ApplicationTimelineInline(admin.TabularInline):
    model = ApplicationTimeline
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'opportunity', 'status', 'applied_at', 'updated_at')
    list_filter = ('status', 'opportunity__company', 'opportunity__job_type')
    search_fields = ('student__user__full_name', 'student__roll_number', 'opportunity__title')
    inlines = [ApplicationTimelineInline]

    def student_name(self, obj):
        return obj.student.user.full_name
    student_name.short_description = 'Student'


@admin.register(ApplicationTimeline)
class ApplicationTimelineAdmin(admin.ModelAdmin):
    list_display = ('application', 'title', 'status', 'created_at')
    list_filter = ('status',)
