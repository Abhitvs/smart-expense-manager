"""
API URL configuration for analytics app.
"""

from django.urls import path
from . import api_views

urlpatterns = [
    path('reports/', api_views.ReportAPIView.as_view(), name='api_report_list'),
]