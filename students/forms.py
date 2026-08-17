from django import forms
from .models import StudentProfile, Resume, Project, Certification, InternshipExperience, Skill, StudentSkill


class StudentProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = [
            'department', 'batch', 'cgpa', 'active_backlogs', 'gender', 'graduation_year',
            'preferred_roles', 'preferred_locations',
            'linkedin_url', 'github_url', 'portfolio_url', 'leetcode_url',
            'bio'
        ]
        widgets = {
            'department': forms.Select(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'batch': forms.Select(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'cgpa': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'step': '0.01', 'min': '0', 'max': '10'}),
            'active_backlogs': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'min': '0'}),
            'gender': forms.Select(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'graduation_year': forms.NumberInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'}),
            'preferred_roles': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Software Engineer, Full Stack Developer, Data Analyst'}),
            'preferred_locations': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Bangalore, Hyderabad, Pune, Remote'}),
            'linkedin_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'https://linkedin.com/in/username'}),
            'github_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'https://github.com/username'}),
            'portfolio_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'https://yourwebsite.com'}),
            'leetcode_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'https://leetcode.com/username'}),
            'bio': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'rows': 3, 'placeholder': 'Brief professional summary highlighting your career goals and interests...'}),
        }


class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ['file', 'is_primary']
        widgets = {
            'file': forms.FileInput(attrs={'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2.5 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100 cursor-pointer'}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'}),
        }

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f:
            if not f.name.lower().endswith(('.pdf', '.doc', '.docx')):
                raise forms.ValidationError("Please upload a PDF or Word document.")
            if f.size > 5 * 1024 * 1024:
                raise forms.ValidationError("File size cannot exceed 5MB.")
        return f


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'tech_stack', 'description', 'repo_url', 'live_url']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'Project Title'}),
            'tech_stack': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. React, Python, Django, PostgreSQL'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'rows': 2, 'placeholder': 'Describe what the project accomplishes and your contributions...'}),
            'repo_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'GitHub Repository URL'}),
            'live_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'Live Demo URL'}),
        }


class CertificationForm(forms.ModelForm):
    class Meta:
        model = Certification
        fields = ['title', 'issuing_organization', 'issue_date', 'credential_id', 'credential_url']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'Certificate / Certification Title'}),
            'issuing_organization': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. AWS, Coursera, Google'}),
            'issue_date': forms.DateInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'type': 'date'}),
            'credential_id': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'Credential ID / License Number'}),
            'credential_url': forms.URLInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'Verification Link'}),
        }


class InternshipExperienceForm(forms.ModelForm):
    class Meta:
        model = InternshipExperience
        fields = ['company_name', 'role', 'location', 'start_date', 'end_date', 'is_current', 'description']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'Company Name'}),
            'role': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Software Engineering Intern'}),
            'location': forms.TextInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'placeholder': 'e.g. Bangalore / Remote'}),
            'start_date': forms.DateInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500', 'type': 'date'}),
            'is_current': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500', 'rows': 2, 'placeholder': 'Key projects worked on and tech stack used...'}),
        }


class AddSkillForm(forms.Form):
    skill_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500',
            'placeholder': 'Skill name (e.g. React, Python, Docker)'
        })
    )
    proficiency = forms.ChoiceField(
        choices=StudentSkill.Proficiency.choices,
        widget=forms.Select(attrs={
            'class': 'w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500'
        })
    )
