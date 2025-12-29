"""
Views for core app.
"""

from django.shortcuts import render
from django.views.generic import TemplateView


class NotificationListView(TemplateView):
    template_name = 'core/notification_list.html'


class MarkNotificationReadView(TemplateView):
    template_name = 'core/notification_read.html'


class SystemSettingsView(TemplateView):
    template_name = 'core/system_settings.html'


class VersionInfoView(TemplateView):
    template_name = 'core/version_info.html'