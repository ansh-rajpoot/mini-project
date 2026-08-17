from django.contrib import admin
from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'tier', 'industry', 'headquarters', 'contact_person', 'contact_email', 'is_active')
    list_filter = ('tier', 'industry', 'is_active')
    search_fields = ('name', 'industry', 'headquarters', 'contact_person')
    prepopulated_fields = {'slug': ('name',)}
