"""
URL configuration for core app.
"""

from django.urls import path, include
from . import views

app_name = 'core'

urlpatterns = [
    # API endpoints
    path('notifications/', views.NotificationListView.as_view(), name='notification_list'),
    path('notifications/<str:notification_id>/read/', views.MarkNotificationReadView.as_view(), name='mark_notification_read'),
    path('settings/', views.SystemSettingsView.as_view(), name='system_settings'),
    path('version/', views.VersionInfoView.as_view(), name='version_info'),
    # AI engine API
    path('ai/', include('apps.ai_engine.api_urls')),
]
