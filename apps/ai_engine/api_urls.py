"""
API URL configuration for ai_engine app.
"""

from django.urls import path
from . import api_views

urlpatterns = [
    path('ocr/', api_views.OCRAPIView.as_view(), name='api_ocr'),
]