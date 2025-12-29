"""
Analytics models for Smart Expense Manager.
Models for storing analytics data, reports, and chart configurations.
"""

from datetime import datetime
from decimal import Decimal
from mongoengine import (
    Document, EmbeddedDocument, StringField, EmailField,
    BooleanField, DateTimeField, FileField, ReferenceField,
    ListField, EmbeddedDocumentField, IntField, DecimalField,
    DictField, FloatField
)
from utils.constants import TIME_PERIODS, CHART_TYPES, EXPORT_FORMATS


class ChartConfiguration(EmbeddedDocument):
    """Chart configuration embedded document."""
    chart_type = StringField(choices=CHART_TYPES, default='pie')
    colors = ListField(StringField())  # Custom color palette
    show_legend = BooleanField(default=True)
    show_labels = BooleanField(default=True)
    show_values = BooleanField(default=True)
    animation_enabled = BooleanField(default=True)
    responsive = BooleanField(default=True)
    custom_options = DictField()  # Additional Chart.js options


class AnalyticsReport(Document):
    """Store analytics reports and dashboards."""
    
    # Basic Information
    user = ReferenceField('UserProfile', required=True)
    title = StringField(required=True, max_length=100)
    description = StringField(max_length=300)
    
    # Report Configuration
    report_type = StringField(
        choices=[
            ('expense_summary', 'Expense Summary'),
            ('category_analysis', 'Category Analysis'),
            ('trend_analysis', 'Trend Analysis'),
            ('budget_performance', 'Budget Performance'),
            ('split_analysis', 'Split Expense Analysis'),
            ('custom', 'Custom Report')
        ],
        required=True
    )
    
    # Time Period
    time_period = StringField(choices=TIME_PERIODS, default='this_month')
    custom_start_date = DateTimeField()
    custom_end_date = DateTimeField()
    
    # Filters
    categories = ListField(ReferenceField('ExpenseCategory'))
    tags = ListField(StringField())
    amount_min = DecimalField(precision=2)
    amount_max = DecimalField(precision=2)
    include_split_expenses = BooleanField(default=True)
    
    # Report Data
    data = DictField()  # Processed report data
    summary_stats = DictField()  # Summary statistics
    
    # Visualization
    charts = ListField(EmbeddedDocumentField(ChartConfiguration))
    
    # Report Settings
    is_scheduled = BooleanField(default=False)
    schedule_frequency = StringField(
        choices=[
            ('daily', 'Daily'),
            ('weekly', 'Weekly'),
            ('monthly', 'Monthly')
        ]
    )
    next_generation = DateTimeField()
    
    # Sharing
    is_public = BooleanField(default=False)
    shared_with = ListField(ReferenceField('UserProfile'))
    share_token = StringField()  # For public sharing
    
    # Status
    is_active = BooleanField(default=True)
    generation_status = StringField(
        choices=[
            ('pending', 'Pending'),
            ('generating', 'Generating'),
            ('completed', 'Completed'),
            ('failed', 'Failed')
        ],
        default='pending'
    )
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    last_generated = DateTimeField()
    generation_time = FloatField()  # Time taken to generate in seconds
    
    # Indexing
    meta = {
        'collection': 'analytics_reports',
        'indexes': [
            'user',
            ('user', 'report_type'),
            'is_scheduled',
            'next_generation',
            'share_token',
            'created_at',
        ]
    }
    
    def generate_share_token(self):
        """Generate unique share token for public sharing."""
        import secrets
        self.share_token = secrets.token_urlsafe(16)
        self.save()
        return self.share_token
    
    def get_date_range(self):
        """Get actual date range for the report."""
        if self.time_period == 'custom':
            return self.custom_start_date, self.custom_end_date
        else:
            from utils.helpers import get_date_range
            return get_date_range(self.time_period)
    
    def schedule_next_generation(self):
        """Schedule next report generation."""
        if not self.is_scheduled:
            return
        
        from datetime import timedelta
        
        if self.schedule_frequency == 'daily':
            self.next_generation = datetime.utcnow() + timedelta(days=1)
        elif self.schedule_frequency == 'weekly':
            self.next_generation = datetime.utcnow() + timedelta(weeks=1)
        elif self.schedule_frequency == 'monthly':
            from dateutil.relativedelta import relativedelta
            self.next_generation = datetime.utcnow() + relativedelta(months=1)
        
        self.save()
    
    def __str__(self):
        return f"Report: {self.title} ({self.user.username})"


class ExpenseAnalytics(Document):
    """Store processed expense analytics data."""
    
    user = ReferenceField('UserProfile', required=True)
    
    # Time Period
    period_type = StringField(
        choices=[
            ('daily', 'Daily'),
            ('weekly', 'Weekly'),
            ('monthly', 'Monthly'),
            ('yearly', 'Yearly')
        ],
        required=True
    )
    period_start = DateTimeField(required=True)
    period_end = DateTimeField(required=True)
    
    # Summary Statistics
    total_expenses = IntField(default=0)
    total_amount = DecimalField(precision=2, default=Decimal('0.00'))
    average_amount = DecimalField(precision=2, default=Decimal('0.00'))
    median_amount = DecimalField(precision=2, default=Decimal('0.00'))
    
    # Category Breakdown
    category_breakdown = DictField()  # {category_id: {count, amount, percentage}}
    top_categories = ListField(DictField())  # Top 5 categories
    
    # Spending Patterns
    daily_amounts = ListField(DecimalField(precision=2))  # Amount per day
    weekly_amounts = ListField(DecimalField(precision=2))  # Amount per week
    hourly_distribution = DictField()  # Spending by hour of day
    weekday_distribution = DictField()  # Spending by day of week
    
    # Comparisons
    previous_period_amount = DecimalField(precision=2)
    growth_rate = FloatField()  # Percentage change from previous period
    
    # Budget Analysis
    budget_performance = DictField()  # Budget vs actual by category
    budget_adherence_score = FloatField(min_value=0, max_value=1)
    
    # Split Expense Analysis
    split_expenses_count = IntField(default=0)
    split_expenses_amount = DecimalField(precision=2, default=Decimal('0.00'))
    pending_settlements = DecimalField(precision=2, default=Decimal('0.00'))
    
    # Advanced Analytics
    spending_velocity = FloatField()  # Rate of spending change
    expense_frequency = FloatField()  # Average expenses per day
    seasonal_index = FloatField()  # Seasonal spending factor
    
    # Data Quality
    completeness_score = FloatField(min_value=0, max_value=1)  # Data completeness
    accuracy_score = FloatField(min_value=0, max_value=1)  # Data accuracy
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    calculation_time = FloatField()  # Time taken to calculate
    
    # Indexing
    meta = {
        'collection': 'expense_analytics',
        'indexes': [
            'user',
            ('user', 'period_type'),
            ('user', 'period_start'),
            'period_start',
            'created_at',
        ]
    }
    
    def get_top_category(self):
        """Get the top spending category."""
        if self.top_categories:
            return self.top_categories[0]
        return None
    
    def get_growth_percentage(self):
        """Get formatted growth percentage."""
        if self.growth_rate is None:
            return "N/A"
        return f"{self.growth_rate:+.1f}%"
    
    def is_spending_increasing(self):
        """Check if spending is increasing compared to previous period."""
        return self.growth_rate and self.growth_rate > 0
    
    def __str__(self):
        return f"Analytics: {self.user.username} - {self.period_type} ({self.period_start.strftime('%Y-%m-%d')})"


class BudgetAnalytics(Document):
    """Store budget performance analytics."""
    
    user = ReferenceField('UserProfile', required=True)
    month = IntField(required=True, min_value=1, max_value=12)
    year = IntField(required=True)
    
    # Overall Budget Performance
    total_budget = DecimalField(precision=2, default=Decimal('0.00'))
    total_spent = DecimalField(precision=2, default=Decimal('0.00'))
    total_remaining = DecimalField(precision=2, default=Decimal('0.00'))
    overall_utilization = FloatField(min_value=0, max_value=1)  # 0-1 scale
    
    # Category-wise Performance
    category_performance = DictField()  # {category_id: {budget, spent, remaining, utilization}}
    
    # Budget Health Indicators
    categories_on_track = IntField(default=0)
    categories_at_risk = IntField(default=0)  # 80-100% utilized
    categories_exceeded = IntField(default=0)  # >100% utilized
    
    # Predictions and Forecasts
    projected_month_end_spending = DecimalField(precision=2)
    projected_overspend = DecimalField(precision=2, default=Decimal('0.00'))
    savings_potential = DecimalField(precision=2, default=Decimal('0.00'))
    
    # Historical Comparison
    previous_month_performance = DictField()
    year_over_year_comparison = DictField()
    
    # Recommendations
    ai_recommendations = ListField(StringField(max_length=200))
    optimization_opportunities = ListField(DictField())
    
    # Alerts and Notifications
    alert_categories = ListField(ReferenceField('ExpenseCategory'))
    notification_sent = BooleanField(default=False)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'budget_analytics',
        'indexes': [
            'user',
            ('user', 'month', 'year'),
            'overall_utilization',
            'categories_exceeded',
            'created_at',
        ]
    }
    
    def get_month_name(self):
        """Get month name."""
        months = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ]
        return months[self.month - 1]
    
    def get_budget_health_score(self):
        """Calculate overall budget health score (0-100)."""
        total_categories = len(self.category_performance)
        if total_categories == 0:
            return 100
        
        # Weight: on_track = 100, at_risk = 50, exceeded = 0
        score = (
            (self.categories_on_track * 100) +
            (self.categories_at_risk * 50) +
            (self.categories_exceeded * 0)
        ) / total_categories
        
        return min(100, max(0, score))
    
    def needs_attention(self):
        """Check if budget needs immediate attention."""
        return self.categories_exceeded > 0 or self.categories_at_risk > 2
    
    def __str__(self):
        return f"Budget Analytics: {self.user.username} - {self.get_month_name()} {self.year}"


class ExportHistory(Document):
    """Track export history and generated files."""
    
    user = ReferenceField('UserProfile', required=True)
    
    # Export Details
    export_type = StringField(choices=EXPORT_FORMATS, required=True)
    content_type = StringField(
        choices=[
            ('expenses', 'Expenses'),
            ('budget_report', 'Budget Report'),
            ('analytics_report', 'Analytics Report'),
            ('split_expenses', 'Split Expenses'),
            ('custom', 'Custom Export')
        ],
        required=True
    )
    
    # Export Configuration
    date_range_start = DateTimeField()
    date_range_end = DateTimeField()
    categories = ListField(ReferenceField('ExpenseCategory'))
    filters_applied = DictField()
    
    # File Information
    filename = StringField(required=True, max_length=200)
    file_path = StringField(max_length=500)
    file_size = IntField()  # Size in bytes
    file_url = StringField(max_length=500)  # For download
    
    # Export Status
    status = StringField(
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
            ('expired', 'Expired')
        ],
        default='pending'
    )
    error_message = StringField()
    
    # Export Statistics
    records_exported = IntField(default=0)
    processing_time = FloatField()  # Time taken in seconds
    
    # File Lifecycle
    expires_at = DateTimeField()  # When file will be deleted
    download_count = IntField(default=0)
    last_downloaded = DateTimeField()
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    completed_at = DateTimeField()
    
    # Indexing
    meta = {
        'collection': 'export_history',
        'indexes': [
            'user',
            ('user', 'content_type'),
            'status',
            'expires_at',
            'created_at',
        ]
    }
    
    def is_expired(self):
        """Check if export file is expired."""
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False
    
    def increment_download_count(self):
        """Increment download counter."""
        self.download_count += 1
        self.last_downloaded = datetime.utcnow()
        self.save()
    
    def get_file_size_formatted(self):
        """Get formatted file size."""
        if not self.file_size:
            return "Unknown"
        
        # Convert bytes to human readable format
        for unit in ['B', 'KB', 'MB', 'GB']:
            if self.file_size < 1024:
                return f"{self.file_size:.1f} {unit}"
            self.file_size /= 1024
        return f"{self.file_size:.1f} TB"
    
    def __str__(self):
        return f"Export: {self.user.username} - {self.content_type} ({self.export_type})"


class DashboardWidget(Document):
    """Store dashboard widget configurations."""
    
    user = ReferenceField('UserProfile', required=True)
    
    # Widget Information
    widget_type = StringField(
        choices=[
            ('expense_summary', 'Expense Summary'),
            ('category_pie', 'Category Pie Chart'),
            ('trend_line', 'Trend Line Chart'),
            ('budget_progress', 'Budget Progress'),
            ('recent_expenses', 'Recent Expenses'),
            ('split_requests', 'Split Requests'),
            ('ai_insights', 'AI Insights'),
            ('quick_stats', 'Quick Statistics')
        ],
        required=True
    )
    
    title = StringField(required=True, max_length=100)
    description = StringField(max_length=200)
    
    # Widget Position and Size
    position_x = IntField(default=0)
    position_y = IntField(default=0)
    width = IntField(default=4)  # Grid units
    height = IntField(default=3)  # Grid units
    
    # Widget Configuration
    configuration = DictField()  # Widget-specific settings
    data_source = DictField()  # Data source configuration
    refresh_interval = IntField(default=300)  # Seconds
    
    # Visibility and Status
    is_visible = BooleanField(default=True)
    is_active = BooleanField(default=True)
    requires_data_refresh = BooleanField(default=True)
    
    # Widget Data (cached)
    cached_data = DictField()
    last_data_refresh = DateTimeField()
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'dashboard_widgets',
        'indexes': [
            'user',
            ('user', 'widget_type'),
            'is_visible',
            'is_active',
            'position_y',
        ]
    }
    
    def needs_refresh(self):
        """Check if widget data needs refresh."""
        if not self.last_data_refresh:
            return True
        
        time_since_refresh = (datetime.utcnow() - self.last_data_refresh).total_seconds()
        return time_since_refresh >= self.refresh_interval
    
    def refresh_data(self, new_data):
        """Refresh widget data."""
        self.cached_data = new_data
        self.last_data_refresh = datetime.utcnow()
        self.requires_data_refresh = False
        self.save()
    
    def update_position(self, x, y, width=None, height=None):
        """Update widget position and size."""
        self.position_x = x
        self.position_y = y
        if width is not None:
            self.width = width
        if height is not None:
            self.height = height
        self.updated_at = datetime.utcnow()
        self.save()
    
    def __str__(self):
        return f"Widget: {self.user.username} - {self.title}"