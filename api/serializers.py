from rest_framework import serializers
from accounts.models import User
from students.models import Department, Batch, Skill, StudentProfile, Resume, Project, Certification, InternshipExperience
from companies.models import Company
from opportunities.models import Opportunity
from applications.models import Application
from placements.models import PlacementRecord
from notifications.models import Notification


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'phone', 'role', 'avatar_url', 'is_verified', 'created_at']


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'code', 'name', 'hod_name']


class BatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Batch
        fields = ['id', 'year', 'name', 'is_active']


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name', 'category']


class CompanySerializer(serializers.ModelSerializer):
    stats = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = ['id', 'name', 'slug', 'logo_url', 'website', 'industry', 'description', 'tier', 'headquarters', 'stats']

    def get_stats(self, obj):
        return obj.get_stats()


class OpportunitySerializer(serializers.ModelSerializer):
    company = CompanySerializer(read_only=True)
    required_skills = SkillSerializer(many=True, read_only=True)
    eligible_departments = DepartmentSerializer(many=True, read_only=True)

    class Meta:
        model = Opportunity
        fields = [
            'id', 'title', 'slug', 'company', 'job_type', 'work_mode', 'location',
            'salary_or_stipend', 'package_numeric', 'openings_count', 'description',
            'responsibilities', 'selection_process', 'min_cgpa', 'max_backlogs',
            'required_skills', 'eligible_departments', 'application_deadline',
            'is_external', 'external_apply_url', 'is_published', 'is_closed', 'created_at'
        ]


class ApplicationSerializer(serializers.ModelSerializer):
    opportunity = OpportunitySerializer(read_only=True)
    student_name = serializers.CharField(source='student.user.full_name', read_only=True)
    roll_number = serializers.CharField(source='student.roll_number', read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'student', 'student_name', 'roll_number', 'opportunity',
            'status', 'stage_notes', 'interview_scheduled_at', 'interview_link_or_venue',
            'is_external_application', 'applied_at', 'updated_at'
        ]


class PlacementRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.full_name', read_only=True)
    company_name = serializers.CharField(source='company.name', read_only=True)

    class Meta:
        model = PlacementRecord
        fields = [
            'id', 'student', 'student_name', 'company', 'company_name',
            'role', 'package_lpa', 'placement_type', 'offer_date',
            'verification_status', 'verified_at'
        ]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'link_url', 'notification_type', 'is_read', 'created_at']


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    department = DepartmentSerializer(read_only=True)
    batch = BatchSerializer(read_only=True)
    skills = SkillSerializer(many=True, read_only=True)
    completion = serializers.SerializerMethodField()

    class Meta:
        model = StudentProfile
        fields = [
            'id', 'user', 'roll_number', 'department', 'batch', 'cgpa',
            'active_backlogs', 'gender', 'graduation_year', 'placement_status',
            'skills', 'preferred_roles', 'preferred_locations',
            'linkedin_url', 'github_url', 'portfolio_url', 'leetcode_url',
            'bio', 'completion'
        ]

    def get_completion(self, obj):
        return obj.calculate_completion()
