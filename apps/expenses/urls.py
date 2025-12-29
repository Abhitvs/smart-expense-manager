"""
URL configuration for expenses app.
"""

from django.urls import path, include
from . import views

app_name = 'expenses'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Expense Management
    path('list/', views.expense_list, name='expense_list'),
    path('manual-add/', views.manual_add_expense, name='manual_add_expense'),
    path('ai-upload/', views.ai_upload_expense, name='ai_upload_expense'),
    path('<str:expense_id>/review/', views.expense_review, name='expense_review'),
    
    # Notifications
    path('notifications/', views.get_notifications, name='get_notifications'),
    
    # Category Management
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.add_category, name='category_create'),
    path('categories/create/', views.add_category, name='add_category'),  # Both names for compatibility
    
    # Budget Management
    path('budgets/', views.budget_list, name='budget_list'),
    path('budgets/add/', views.add_budget, name='budget_create'),
    path('budgets/create/', views.add_budget, name='add_budget'),  # Both names for compatibility
    
    # Expense Detail (must be after specific paths)
    path('<str:expense_id>/', views.expense_detail, name='expense_detail'),
    path('<str:expense_id>/edit/', views.edit_expense, name='expense_edit'),
    path('<str:expense_id>/delete/', views.delete_expense, name='expense_delete'),
    path('<str:expense_id>/split/', views.split_expense, name='expense_split'),
    
    # API endpoints
    path('api/', include('apps.expenses.api_urls')),
]