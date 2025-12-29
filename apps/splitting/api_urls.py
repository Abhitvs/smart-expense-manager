"""
API URL configuration for splitting app.
"""

from django.urls import path
from . import api_views

urlpatterns = [
    path('splits/', api_views.SplitAPIView.as_view(), name='api_split_list'),
]