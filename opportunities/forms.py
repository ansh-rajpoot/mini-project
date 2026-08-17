from django import forms
from .models import Opportunity
from companies.models import Company
from students.models import Department, Batch, Skill


class OpportunityForm(forms.ModelForm):
    class Meta:
        model = Opportunity
        fields = [
            'company', 'title', 'job_type', 'work_mode', 'location',
            'salary_or_stipend', 'package_numeric', 'openings_count',
            'description', 'responsibilities', 'selection_process',
            'eligible_departments', 'min_cgpa', 'max_backlogs', 'eligible_batches', 'required_skills',
            'application_deadline', 'external_apply_url', 'is_external',
            'is_published', 'is_closed'
        ]
        widgets = {
            'company': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'title': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Software Development Engineer - I'}),
            'job_type': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'work_mode': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'location': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Bangalore, Hyderabad, Pune, Remote'}),
            'salary_or_stipend': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. ₹14.0 - ₹18.0 LPA or ₹45,000 / month'}),
            'package_numeric': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'step': '0.1', 'placeholder': '14.0'}),
            'openings_count': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'min': '1'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'rows': 4, 'placeholder': 'Detailed role overview, tech stack, and team expectations...'}),
            'responsibilities': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'rows': 3, 'placeholder': 'Day-to-day responsibilities, deliverables, and project impact...'}),
            'selection_process': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'rows': 2, 'placeholder': '1. Online Assessment (DSA/Aptitude) -> 2. Tech Interview 1 -> 3. HR Round'}),
            'eligible_departments': forms.SelectMultiple(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500 h-28'}),
            'min_cgpa': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'step': '0.01', 'min': '0', 'max': '10'}),
            'max_backlogs': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'min': '0'}),
            'eligible_batches': forms.SelectMultiple(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500 h-24'}),
            'required_skills': forms.SelectMultiple(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500 h-28'}),
            'application_deadline': forms.DateTimeInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'type': 'datetime-local'}),
            'external_apply_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'https://careers.company.com/apply/123'}),
            'is_external': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'}),
            'is_closed': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'}),
        }
