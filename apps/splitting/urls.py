"""
URL configuration for splitting app.
"""

from django.urls import path, include
from . import views

app_name = 'splitting'

urlpatterns = [
    # Split Expense Management
    path('', views.SplitListView.as_view(), name='split_list'),
    path('create/', views.SplitCreateView.as_view(), name='split_create'),
    path('<str:split_id>/', views.SplitDetailView.as_view(), name='split_detail'),
    path('<str:split_id>/edit/', views.SplitEditView.as_view(), name='split_edit'),
    path('<str:split_id>/delete/', views.SplitDeleteView.as_view(), name='split_delete'),
    
    # Split Requests
    path('request/<str:split_id>/', views.SplitRequestView.as_view(), name='split_request'),
    path('request/<str:split_id>/accept/', views.AcceptSplitView.as_view(), name='accept_split'),
    path('request/<str:split_id>/decline/', views.DeclineSplitView.as_view(), name='decline_split'),
    
    # Payments and Settlements
    path('<str:split_id>/pay/', views.RecordPaymentView.as_view(), name='record_payment'),
    path('settlements/', views.SettlementListView.as_view(), name='settlement_list'),
    path('settlements/create/', views.SettlementCreateView.as_view(), name='settlement_create'),
    
    # Group Management
    path('groups/', views.GroupListView.as_view(), name='group_list'),
    path('groups/create/', views.GroupCreateView.as_view(), name='group_create'),
    path('groups/<str:group_id>/', views.GroupDetailView.as_view(), name='group_detail'),
    path('groups/<str:group_id>/join/', views.JoinGroupView.as_view(), name='join_group'),
    path('groups/join/<str:join_code>/', views.JoinGroupByCodeView.as_view(), name='join_group_by_code'),
    
    # API endpoints
    path('api/', include('apps.splitting.api_urls')),
]