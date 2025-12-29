"""
API URL configuration for expenses app.
"""

from django.urls import path
from . import api_views

urlpatterns = [
    path('expenses/', api_views.ExpenseListAPIView.as_view(), name='api_expense_list'),
    path('categories/', api_views.CategoryListAPIView.as_view(), name='api_category_list'),
]