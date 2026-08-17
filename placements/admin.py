from django.contrib import admin
from .models import PlacementRecord


@admin.register(PlacementRecord)
class PlacementRecordAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'company', 'role', 'package_lpa', 'placement_type', 'verification_status', 'offer_date')
    list_filter = ('verification_status', 'placement_type', 'company')
    search_fields = ('student__user__full_name', 'student__roll_number', 'company__name', 'role')

    def student_name(self, obj):
        return obj.student.user.full_name
    student_name.short_description = 'Student'
