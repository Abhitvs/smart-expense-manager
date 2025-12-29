"""
Expense models for Smart Expense Manager.
MongoEngine models for expenses, categories, budgets, and related functionality.
"""

from datetime import datetime
from decimal import Decimal
from mongoengine import (
    Document, EmbeddedDocument, StringField, EmailField,
    BooleanField, DateTimeField, FileField, ReferenceField,
    ListField, EmbeddedDocumentField, IntField, DecimalField,
    DictField, PointField, FloatField
)
from utils.validators import (
    validate_positive_amount, validate_expense_date,
    validate_receipt_file, validate_tags_list
)
from utils.constants import EXPENSE_CATEGORIES


class ExpenseCategory(Document):
    """Expense categories for classification."""
    
    name = StringField(required=True, max_length=50)
    slug = StringField(required=True, max_length=50)
    description = StringField(max_length=200)
    
    # User Association (optional - if None, it's a global category)
    user = ReferenceField('UserProfile', required=False)
    
    # Visual Properties
    icon = StringField(max_length=50, default='fas fa-tag')  # Font Awesome class
    color = StringField(max_length=7, default='#2C5F89')  # Hex color
    
    # Category Settings
    is_active = BooleanField(default=True)
    is_system = BooleanField(default=False)  # System categories can't be deleted
    parent_category = ReferenceField('self')  # For subcategories
    budget_limit = DecimalField(precision=2, required=False)  # Monthly budget limit
    
    # Usage Statistics
    usage_count = IntField(default=0)
    total_amount = DecimalField(precision=2, default=Decimal('0.00'))
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'expense_categories',
        'indexes': [
            ('user', 'name'),  # Unique per user
            ('user', 'slug'),  # Unique per user
            'name',
            'slug',
            'is_active',
            'usage_count',
            'parent_category',
        ]
    }
    
    def increment_usage(self, amount=None):
        """Increment usage statistics."""
        self.usage_count += 1
        if amount:
            self.total_amount += Decimal(str(amount))
        self.updated_at = datetime.utcnow()
        self.save()
    
    def get_subcategories(self):
        """Get all subcategories."""
        return ExpenseCategory.objects(parent_category=self, is_active=True)
    
    def __str__(self):
        return self.name


class ExpenseTag(EmbeddedDocument):
    """Embedded document for expense tags."""
    name = StringField(required=True, max_length=30)
    color = StringField(max_length=7, default='#6C5CE7')
    created_at = DateTimeField(default=datetime.utcnow)


class ExpenseLocation(EmbeddedDocument):
    """Embedded document for expense location."""
    name = StringField(max_length=100)  # Place name
    address = StringField(max_length=200)
    city = StringField(max_length=50)
    state = StringField(max_length=50)
    country = StringField(max_length=50, default='India')
    coordinates = PointField()  # GeoJSON point [longitude, latitude]


class ItemizedExpense(EmbeddedDocument):
    """Embedded document for itemized expense details."""
    description = StringField(max_length=200)
    amount = DecimalField(precision=2, min_value=Decimal('0.01'))
    category = ReferenceField('ExpenseCategory')
    category_confidence = FloatField(min_value=0, max_value=1)
    ai_reasoning = StringField(max_length=500)  # Increased from 300 to 500
    
    def __str__(self):
        return f"{self.description} - ₹{self.amount}"


class Expense(Document):
    """Main expense document."""
    
    # Basic Information
    user = ReferenceField('UserProfile', required=True)
    amount = DecimalField(
        required=True, 
        precision=2, 
        min_value=Decimal('0.01'),
        validation=validate_positive_amount
    )
    description = StringField(max_length=200)
    category = ReferenceField('ExpenseCategory', required=True)
    
    # Date and Time
    date = DateTimeField(required=True, validation=validate_expense_date)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Receipt and Documentation
    receipt_image = FileField()  # GridFS for receipt images
    receipt_text = StringField()  # OCR extracted text
    receipt_data = DictField()  # Structured data from OCR
    
    # Merchant Information
    merchant_name = StringField(max_length=100)
    merchant_category = StringField(max_length=50)  # MCC or similar
    
    # Payment Information
    payment_method = StringField(
        max_length=20,
        choices=[
            ('cash', 'Cash'),
            ('card', 'Debit/Credit Card'),
            ('upi', 'UPI'),
            ('wallet', 'Digital Wallet'),
            ('bank_transfer', 'Bank Transfer'),
            ('other', 'Other')
        ],
        default='cash'
    )
    account_used = StringField(max_length=100)  # Bank account or card used
    
    # Categorization and Organization
    tags = ListField(EmbeddedDocumentField(ExpenseTag), validation=validate_tags_list)
    notes = StringField(max_length=500)
    
    # Location Information
    location = EmbeddedDocumentField(ExpenseLocation)
    
    # Status and Flags
    is_recurring = BooleanField(default=False)
    recurring_pattern = StringField(
        choices=[
            ('daily', 'Daily'),
            ('weekly', 'Weekly'),
            ('monthly', 'Monthly'),
            ('yearly', 'Yearly')
        ]
    )
    
    is_split = BooleanField(default=False)
    split_count = IntField(default=0)
    
    is_business = BooleanField(default=False)
    is_tax_deductible = BooleanField(default=False)
    
    # AI and Automation
    is_auto_categorized = BooleanField(default=False)
    ai_confidence_score = FloatField(min_value=0, max_value=1)
    ai_suggestions = ListField(StringField())
    
    # Verification and Approval (for business use)
    is_verified = BooleanField(default=True)
    verified_by = ReferenceField('UserProfile')
    verification_notes = StringField(max_length=200)
    
    # Currency (for future multi-currency support)
    currency = StringField(max_length=3, default='INR')
    original_amount = DecimalField(precision=2)  # Original amount in foreign currency
    exchange_rate = FloatField()
    
    # Budget Impact
    budget_category = ReferenceField('Budget')
    exceeds_budget = BooleanField(default=False)
    
    # Itemized Expenses (for detailed breakdown)
    itemized_expenses = ListField(EmbeddedDocumentField(ItemizedExpense))
    
    # Indexing
    meta = {
        'collection': 'expenses',
        'indexes': [
            'user',
            ('user', 'date'),
            ('user', 'category'),
            ('user', 'amount'),
            'date',
            'category',
            'merchant_name',
            'is_split',
            'is_recurring',
            'created_at',
            ('user', 'created_at'),
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamps and category usage."""
        self.updated_at = datetime.utcnow()
        
        # Update category usage if this is a new expense
        if not self.id and self.category:
            self.category.increment_usage(self.amount)
        
        super().save(*args, **kwargs)
    
    def get_display_amount(self):
        """Get formatted amount for display."""
        from utils.helpers import format_currency
        return format_currency(self.amount)
    
    def get_receipt_url(self):
        """Get receipt image URL if available."""
        if self.receipt_image:
            return f"/media/receipts/{self.receipt_image.filename}"
        return None
    
    def add_tag(self, tag_name, tag_color='#6C5CE7'):
        """Add a tag to the expense."""
        # Check if tag already exists
        existing_tags = [tag.name.lower() for tag in self.tags]
        if tag_name.lower() not in existing_tags:
            new_tag = ExpenseTag(name=tag_name, color=tag_color)
            self.tags.append(new_tag)
            self.save()
    
    def remove_tag(self, tag_name):
        """Remove a tag from the expense."""
        self.tags = [tag for tag in self.tags if tag.name.lower() != tag_name.lower()]
        self.save()
    
    def is_recent(self, days=7):
        """Check if expense is recent."""
        from datetime import timedelta
        return (datetime.utcnow().date() - self.date.date()).days <= days
    
    def __str__(self):
        return f"{self.user.username} - {self.get_display_amount()} - {self.description or 'No description'}"


class Budget(Document):
    """Budget management for expense categories."""
    
    user = ReferenceField('UserProfile', required=True)
    category = ReferenceField('ExpenseCategory', required=True)
    
    # Budget Details
    monthly_limit = DecimalField(
        required=True,
        precision=2,
        min_value=Decimal('0.01'),
        validation=validate_positive_amount
    )
    current_spent = DecimalField(precision=2, default=Decimal('0.00'))
    
    # Time Period
    month = IntField(required=True, min_value=1, max_value=12)
    year = IntField(required=True)
    
    # Budget Settings
    is_active = BooleanField(default=True)
    auto_rollover = BooleanField(default=False)  # Rollover unused budget
    alert_threshold = FloatField(default=0.8, min_value=0.1, max_value=1.0)  # Alert at 80%
    
    # Notifications
    alert_sent = BooleanField(default=False)
    exceeded_alert_sent = BooleanField(default=False)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'budgets',
        'indexes': [
            'user',
            ('user', 'category'),
            ('user', 'month', 'year'),
            ('category', 'month', 'year'),
            'is_active',
        ]
    }
    
    def get_remaining_budget(self):
        """Get remaining budget amount."""
        return max(Decimal('0.00'), self.monthly_limit - self.current_spent)
    
    def get_spent_percentage(self):
        """Get percentage of budget spent."""
        if self.monthly_limit == 0:
            return 0
        return min(100, (float(self.current_spent) / float(self.monthly_limit)) * 100)
    
    def is_exceeded(self):
        """Check if budget is exceeded."""
        return self.current_spent > self.monthly_limit
    
    def is_near_limit(self):
        """Check if spending is near budget limit."""
        return self.get_spent_percentage() >= (self.alert_threshold * 100)
    
    def add_expense(self, amount):
        """Add expense amount to current spent."""
        self.current_spent += Decimal(str(amount))
        self.updated_at = datetime.utcnow()
        
        # Check for alerts
        if self.is_exceeded() and not self.exceeded_alert_sent:
            self.send_exceeded_alert()
        elif self.is_near_limit() and not self.alert_sent:
            self.send_threshold_alert()
        
        self.save()
    
    def subtract_expense(self, amount):
        """Subtract expense amount from current spent (for deletions/edits)."""
        self.current_spent = max(Decimal('0.00'), self.current_spent - Decimal(str(amount)))
        self.updated_at = datetime.utcnow()
        
        # Reset alerts if back under threshold
        if not self.is_exceeded():
            self.exceeded_alert_sent = False
        if not self.is_near_limit():
            self.alert_sent = False
        
        self.save()
    
    def send_threshold_alert(self):
        """Send alert when threshold is reached."""
        from apps.core.models import Notification
        
        notification = Notification(
            user=self.user,
            title=f"Budget Alert: {self.category.name}",
            message=f"You've spent {self.get_spent_percentage():.1f}% of your {self.category.name} budget for {self.get_month_name()} {self.year}.",
            notification_type='budget_alert',
            priority='medium',
            related_object_id=str(self.id),
            related_object_type='Budget'
        )
        notification.save()
        
        self.alert_sent = True
        self.save()
    
    def send_exceeded_alert(self):
        """Send alert when budget is exceeded."""
        from apps.core.models import Notification
        
        excess_amount = self.current_spent - self.monthly_limit
        
        notification = Notification(
            user=self.user,
            title=f"Budget Exceeded: {self.category.name}",
            message=f"You've exceeded your {self.category.name} budget by ₹{excess_amount:.2f} for {self.get_month_name()} {self.year}.",
            notification_type='budget_alert',
            priority='high',
            related_object_id=str(self.id),
            related_object_type='Budget'
        )
        notification.save()
        
        self.exceeded_alert_sent = True
        self.save()
    
    def get_month_name(self):
        """Get month name from month number."""
        months = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ]
        return months[self.month - 1]
    
    def reset_monthly(self):
        """Reset budget for new month."""
        self.current_spent = Decimal('0.00')
        self.alert_sent = False
        self.exceeded_alert_sent = False
        self.updated_at = datetime.utcnow()
        self.save()
    
    @classmethod
    def get_or_create_budget(cls, user, category, month, year, monthly_limit):
        """Get existing budget or create new one."""
        budget = cls.objects(
            user=user,
            category=category,
            month=month,
            year=year
        ).first()
        
        if not budget:
            budget = cls(
                user=user,
                category=category,
                month=month,
                year=year,
                monthly_limit=monthly_limit
            )
            budget.save()
        
        return budget
    
    def __str__(self):
        return f"{self.user.username} - {self.category.name} - {self.get_month_name()} {self.year}"


class RecurringExpense(Document):
    """Template for recurring expenses."""
    
    user = ReferenceField('UserProfile', required=True)
    template_name = StringField(required=True, max_length=100)
    
    # Expense Template
    amount = DecimalField(required=True, precision=2, min_value=Decimal('0.01'))
    description = StringField(max_length=200)
    category = ReferenceField('ExpenseCategory', required=True)
    merchant_name = StringField(max_length=100)
    payment_method = StringField(max_length=20, default='cash')
    
    # Recurrence Pattern
    frequency = StringField(
        required=True,
        choices=[
            ('daily', 'Daily'),
            ('weekly', 'Weekly'),
            ('monthly', 'Monthly'),
            ('quarterly', 'Quarterly'),
            ('yearly', 'Yearly')
        ]
    )
    interval = IntField(default=1, min_value=1)  # Every N periods
    
    # Schedule
    start_date = DateTimeField(required=True)
    end_date = DateTimeField()  # Optional end date
    next_due_date = DateTimeField(required=True)
    
    # Status
    is_active = BooleanField(default=True)
    auto_create = BooleanField(default=False)  # Auto create expenses
    last_created = DateTimeField()
    created_count = IntField(default=0)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'recurring_expenses',
        'indexes': [
            'user',
            ('user', 'is_active'),
            'next_due_date',
            'frequency',
            'auto_create',
        ]
    }
    
    def create_expense(self):
        """Create expense from this template."""
        expense = Expense(
            user=self.user,
            amount=self.amount,
            description=self.description,
            category=self.category,
            merchant_name=self.merchant_name,
            payment_method=self.payment_method,
            date=self.next_due_date,
            is_recurring=True
        )
        expense.save()
        
        # Update template
        self.last_created = datetime.utcnow()
        self.created_count += 1
        self.calculate_next_due_date()
        self.save()
        
        return expense
    
    def calculate_next_due_date(self):
        """Calculate next due date based on frequency."""
        from datetime import timedelta
        from dateutil.relativedelta import relativedelta
        
        current_due = self.next_due_date
        
        if self.frequency == 'daily':
            self.next_due_date = current_due + timedelta(days=self.interval)
        elif self.frequency == 'weekly':
            self.next_due_date = current_due + timedelta(weeks=self.interval)
        elif self.frequency == 'monthly':
            self.next_due_date = current_due + relativedelta(months=self.interval)
        elif self.frequency == 'quarterly':
            self.next_due_date = current_due + relativedelta(months=3 * self.interval)
        elif self.frequency == 'yearly':
            self.next_due_date = current_due + relativedelta(years=self.interval)
        
        # Check if we've reached the end date
        if self.end_date and self.next_due_date > self.end_date:
            self.is_active = False
    
    def is_due(self):
        """Check if expense is due."""
        return datetime.utcnow().date() >= self.next_due_date.date()
    
    def __str__(self):
        return f"{self.user.username} - {self.template_name} ({self.frequency})"