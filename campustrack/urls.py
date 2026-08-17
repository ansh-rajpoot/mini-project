from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', include('core.urls')),
    path('auth/', include('accounts.urls')),
    path('student/', include('students.urls')),
    path('portal/', include('opportunities.urls')),
    path('portal/', include('applications.urls')),
    path('portal/', include('companies.urls')),
    path('portal/', include('placements.urls')),
    path('portal/', include('notifications.urls')),
    path('portal/', include('analytics.urls')),
    path('api/', include('api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
