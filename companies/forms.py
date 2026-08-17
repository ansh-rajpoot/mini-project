from django import forms
from .models import Company


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = [
            'name', 'industry', 'tier', 'website', 'headquarters',
            'contact_person', 'contact_email', 'contact_phone',
            'description', 'logo', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Google India'}),
            'industry': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Cloud Computing / AI'}),
            'tier': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'website': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'https://careers.google.com'}),
            'headquarters': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Bangalore, India'}),
            'contact_person': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Priya Nair (Lead Campus Recruiter)'}),
            'contact_email': forms.EmailInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'recruiter@company.com'}),
            'contact_phone': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': '+91 9876543210'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'rows': 4, 'placeholder': 'Overview of the company, recruitment culture, and technology domains...'}),
            'logo': forms.FileInput(attrs={'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2.5 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100 cursor-pointer'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'}),
        }
