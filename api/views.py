from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from opportunities.models import Opportunity
from opportunities.services import OpportunityEligibilityService, SmartRecommendationService
from applications.models import Application
from companies.models import Company
from placements.models import PlacementRecord
from notifications.models import Notification
from students.models import StudentProfile
from analytics.services import AnalyticsService
from .serializers import (
    OpportunitySerializer, ApplicationSerializer, CompanySerializer,
    PlacementRecordSerializer, NotificationSerializer, StudentProfileSerializer
)


class OpportunityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Opportunity.objects.filter(is_published=True).select_related('company')
    serializer_class = OpportunitySerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=['get'])
    def eligibility(self, request, pk=None):
        opp = self.get_object()
        if not hasattr(request.user, 'student_profile'):
            return Response({'error': 'Only students have eligibility analysis.'}, status=status.HTTP_400_BAD_REQUEST)
        
        result = OpportunityEligibilityService.check_eligibility(request.user.student_profile, opp)
        rec = SmartRecommendationService.calculate_match_score(request.user.student_profile, opp)
        return Response({
            'eligibility': result,
            'recommendation': rec
        })


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_student:
            return Application.objects.filter(student__user=user).select_related('opportunity__company')
        elif user.is_officer:
            return Application.objects.all().select_related('student__user', 'opportunity__company')
        return Application.objects.none()


class CompanyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Company.objects.filter(is_active=True)
    serializer_class = CompanySerializer
    permission_classes = [permissions.IsAuthenticated]


class StudentProfileAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not hasattr(request.user, 'student_profile'):
            return Response({'error': 'User is not a student'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = StudentProfileSerializer(request.user.student_profile)
        return Response(serializer.data)


class AnalyticsSummaryAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not request.user.is_officer:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        metrics = AnalyticsService.get_officer_dashboard_metrics()
        chart_data = AnalyticsService.get_chart_data()
        return Response({
            'metrics': metrics,
            'charts': chart_data
        })


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.save()
        return Response({'status': 'marked as read'})
