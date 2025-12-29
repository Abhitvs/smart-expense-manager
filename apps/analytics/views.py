"""
Views for analytics app.
"""

from django.shortcuts import render
from django.views.generic import TemplateView


class AnalyticsOverviewView(TemplateView):
    template_name = 'analytics/overview.html'


class ReportListView(TemplateView):
    template_name = 'analytics/report_list.html'


class ReportCreateView(TemplateView):
    template_name = 'analytics/report_form.html'


class ReportDetailView(TemplateView):
    template_name = 'analytics/report_detail.html'


class ReportExportView(TemplateView):
    template_name = 'analytics/report_export.html'


class CategoryBreakdownChartView(TemplateView):
    template_name = 'analytics/category_breakdown.html'


class SpendingTrendChartView(TemplateView):
    template_name = 'analytics/spending_trends.html'


class BudgetPerformanceChartView(TemplateView):
    template_name = 'analytics/budget_performance.html'


class ExportView(TemplateView):
    template_name = 'analytics/export.html'


class ExportHistoryView(TemplateView):
    template_name = 'analytics/export_history.html'


class DownloadExportView(TemplateView):
    template_name = 'analytics/download_export.html'


class WidgetListView(TemplateView):
    template_name = 'analytics/widget_list.html'


class WidgetConfigureView(TemplateView):
    template_name = 'analytics/widget_configure.html'