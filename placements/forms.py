from django import forms
from .models import PlacementRecord
from students.models import StudentProfile
from companies.models import Company
from opportunities.models import Opportunity


class PlacementRecordForm(forms.ModelForm):
    class Meta:
        model = PlacementRecord
        fields = [
            'student', 'company', 'opportunity', 'role', 'package_lpa',
            'placement_type', 'offer_date', 'joining_date', 'offer_letter',
            'verification_status', 'remarks'
        ]
        widgets = {
            'student': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'company': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'opportunity': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'role': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. SDE-1 / Graduate Engineer Trainee'}),
            'package_lpa': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'step': '0.1', 'placeholder': '12.5'}),
            'placement_type': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'offer_date': forms.DateInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'type': 'date'}),
            'joining_date': forms.DateInput(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'type': 'date'}),
            'offer_letter': forms.FileInput(attrs={'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2.5 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100 cursor-pointer'}),
            'verification_status': forms.Select(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'remarks': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'rows': 2, 'placeholder': 'Optional internal notes from placement cell...'}),
        }
