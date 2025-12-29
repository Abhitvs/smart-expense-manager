"""
URL configuration for analytics app.
"""

from django.urls import path, include
from . import views

app_name = 'analytics'

urlpatterns = [
    # Reports and Analytics
    path('', views.AnalyticsOverviewView.as_view(), name='analytics_overview'),
    path('reports/', views.ReportListView.as_view(), name='report_list'),
    path('reports/create/', views.ReportCreateView.as_view(), name='report_create'),
    path('reports/<str:report_id>/', views.ReportDetailView.as_view(), name='report_detail'),
    path('reports/<str:report_id>/export/', views.ReportExportView.as_view(), name='report_export'),
    
    # Charts and Visualizations
    path('charts/category-breakdown/', views.CategoryBreakdownChartView.as_view(), name='category_breakdown_chart'),
    path('charts/spending-trends/', views.SpendingTrendChartView.as_view(), name='spending_trend_chart'),
    path('charts/budget-performance/', views.BudgetPerformanceChartView.as_view(), name='budget_performance_chart'),
    
    # Exports
    path('export/', views.ExportView.as_view(), name='export'),
    path('export/history/', views.ExportHistoryView.as_view(), name='export_history'),
    path('export/download/<str:export_id>/', views.DownloadExportView.as_view(), name='download_export'),
    
    # Dashboard Widgets
    path('widgets/', views.WidgetListView.as_view(), name='widget_list'),
    path('widgets/configure/', views.WidgetConfigureView.as_view(), name='widget_configure'),
    
    # API endpoints
    path('api/', include('apps.analytics.api_urls')),
]