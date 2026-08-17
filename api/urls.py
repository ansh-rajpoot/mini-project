from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'opportunities', views.OpportunityViewSet, basename='api-opportunities')
router.register(r'applications', views.ApplicationViewSet, basename='api-applications')
router.register(r'companies', views.CompanyViewSet, basename='api-companies')
router.register(r'notifications', views.NotificationViewSet, basename='api-notifications')

app_name = 'api'

urlpatterns = [
    path('v1/', include(router.urls)),
    path('v1/student/profile/', views.StudentProfileAPIView.as_view(), name='api-student-profile'),
    path('v1/analytics/summary/', views.AnalyticsSummaryAPIView.as_view(), name='api-analytics-summary'),
]
