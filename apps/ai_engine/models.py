"""
AI Engine models for Smart Expense Manager.
Models for OCR processing, AI categorization, and insights generation.
"""

from datetime import datetime
from decimal import Decimal
from mongoengine import (
    Document, EmbeddedDocument, StringField, EmailField,
    BooleanField, DateTimeField, FileField, ReferenceField,
    ListField, EmbeddedDocumentField, IntField, DecimalField,
    DictField, FloatField
)


class OCRResult(Document):
    """Store OCR processing results."""
    
    # Source Information
    expense = ReferenceField('Expense', required=True)
    receipt_image = FileField()  # Original receipt image
    
    # OCR Processing
    raw_text = StringField()  # Raw text extracted from OCR
    confidence_score = FloatField(min_value=0, max_value=1)
    processing_time = FloatField()  # Time taken in seconds
    ocr_engine = StringField(default='tesseract')
    ocr_version = StringField()
    
    # Extracted Data
    extracted_data = DictField()  # Structured data extracted from receipt
    
    # Processing Status
    status = StringField(
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed')
        ],
        default='pending'
    )
    error_message = StringField()
    
    # Validation
    is_validated = BooleanField(default=False)
    validated_by = ReferenceField('UserProfile')
    validation_notes = StringField(max_length=300)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    processed_at = DateTimeField()
    
    # Indexing
    meta = {
        'collection': 'ocr_results',
        'indexes': [
            'expense',
            'status',
            'confidence_score',
            'created_at',
            'is_validated',
        ]
    }
    
    def get_merchant_name(self):
        """Extract merchant name from OCR data."""
        return self.extracted_data.get('merchant_name', '')
    
    def get_total_amount(self):
        """Extract total amount from OCR data."""
        amount_str = self.extracted_data.get('total_amount', '0')
        try:
            return Decimal(str(amount_str))
        except:
            return Decimal('0.00')
    
    def get_transaction_date(self):
        """Extract transaction date from OCR data."""
        return self.extracted_data.get('transaction_date')
    
    def get_items(self):
        """Extract line items from OCR data."""
        return self.extracted_data.get('items', [])
    
    def is_high_confidence(self):
        """Check if OCR has high confidence."""
        return self.confidence_score and self.confidence_score >= 0.8
    
    def validate_result(self, user, notes=''):
        """Mark OCR result as validated."""
        self.is_validated = True
        self.validated_by = user
        self.validation_notes = notes
        self.save()
    
    def __str__(self):
        return f"OCR Result for {self.expense.id} - {self.status}"


class AICategorizationResult(Document):
    """Store AI categorization results."""
    
    # Source Information
    expense = ReferenceField('Expense', required=True)
    input_text = StringField(required=True)  # Text used for categorization
    
    # AI Processing
    suggested_category = ReferenceField('ExpenseCategory')
    confidence_score = FloatField(min_value=0, max_value=1)
    alternative_categories = ListField(ReferenceField('ExpenseCategory'))
    
    # AI Model Information
    model_name = StringField(default='gemini-1.5-flash')
    model_version = StringField()
    processing_time = FloatField()
    
    # Processing Status
    status = StringField(
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed')
        ],
        default='pending'
    )
    error_message = StringField()
    
    # AI Response Data
    ai_response = DictField()  # Full AI response for debugging
    reasoning = StringField(max_length=500)  # AI's reasoning for categorization
    
    # User Feedback
    user_accepted = BooleanField()
    user_feedback = StringField(max_length=300)
    actual_category = ReferenceField('ExpenseCategory')  # User's final choice
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    processed_at = DateTimeField()
    
    # Indexing
    meta = {
        'collection': 'ai_categorization_results',
        'indexes': [
            'expense',
            'suggested_category',
            'confidence_score',
            'status',
            'user_accepted',
            'created_at',
        ]
    }
    
    def accept_suggestion(self, user_feedback=''):
        """Mark AI suggestion as accepted by user."""
        self.user_accepted = True
        self.actual_category = self.suggested_category
        if user_feedback:
            self.user_feedback = user_feedback
        self.save()
    
    def reject_suggestion(self, actual_category, user_feedback=''):
        """Mark AI suggestion as rejected and set actual category."""
        self.user_accepted = False
        self.actual_category = actual_category
        if user_feedback:
            self.user_feedback = user_feedback
        self.save()
    
    def is_high_confidence(self):
        """Check if AI categorization has high confidence."""
        return self.confidence_score and self.confidence_score >= 0.7
    
    def __str__(self):
        return f"AI Categorization for {self.expense.id} - {self.suggested_category.name if self.suggested_category else 'None'}"


class SpendingPattern(Document):
    """Store analyzed spending patterns."""
    
    user = ReferenceField('UserProfile', required=True)
    
    # Pattern Information
    pattern_type = StringField(
        choices=[
            ('daily', 'Daily Pattern'),
            ('weekly', 'Weekly Pattern'),
            ('monthly', 'Monthly Pattern'),
            ('category', 'Category Pattern'),
            ('merchant', 'Merchant Pattern'),
            ('seasonal', 'Seasonal Pattern'),
            ('anomaly', 'Spending Anomaly')
        ],
        required=True
    )
    
    # Pattern Data
    pattern_data = DictField()  # Flexible storage for pattern-specific data
    
    # Analysis Period
    analysis_start_date = DateTimeField(required=True)
    analysis_end_date = DateTimeField(required=True)
    
    # Insights
    description = StringField(max_length=300)
    insights = ListField(StringField(max_length=200))
    recommendations = ListField(StringField(max_length=200))
    
    # Statistics
    total_expenses = IntField()
    total_amount = DecimalField(precision=2)
    average_amount = DecimalField(precision=2)
    
    # AI Analysis
    confidence_score = FloatField(min_value=0, max_value=1)
    ai_generated = BooleanField(default=True)
    model_version = StringField()
    
    # Status
    is_active = BooleanField(default=True)
    is_significant = BooleanField(default=False)  # Significant pattern worth highlighting
    
    # User Interaction
    user_rating = IntField(min_value=1, max_value=5)  # User's rating of pattern usefulness
    user_notes = StringField(max_length=300)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    last_updated = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'spending_patterns',
        'indexes': [
            'user',
            ('user', 'pattern_type'),
            'is_significant',
            'confidence_score',
            'created_at',
            'analysis_end_date',
        ]
    }
    
    def rate_pattern(self, rating, notes=''):
        """Allow user to rate the pattern's usefulness."""
        self.user_rating = rating
        if notes:
            self.user_notes = notes
        self.save()
    
    def is_recent(self, days=30):
        """Check if pattern analysis is recent."""
        from datetime import timedelta
        return (datetime.utcnow() - self.created_at).days <= days
    
    def __str__(self):
        return f"Pattern: {self.user.username} - {self.pattern_type}"


class BudgetPrediction(Document):
    """Store budget predictions and forecasts."""
    
    user = ReferenceField('UserProfile', required=True)
    category = ReferenceField('ExpenseCategory')  # None for overall prediction
    
    # Prediction Period
    prediction_month = IntField(required=True, min_value=1, max_value=12)
    prediction_year = IntField(required=True)
    
    # Predictions
    predicted_amount = DecimalField(precision=2, required=True)
    confidence_level = FloatField(min_value=0, max_value=1)
    prediction_range_low = DecimalField(precision=2)  # Lower bound
    prediction_range_high = DecimalField(precision=2)  # Upper bound
    
    # Historical Data Used
    historical_months = IntField(default=6)  # Months of data used for prediction
    data_quality_score = FloatField(min_value=0, max_value=1)
    
    # Prediction Factors
    factors_considered = ListField(StringField())  # List of factors that influenced prediction
    seasonal_adjustment = FloatField()  # Seasonal adjustment factor
    trend_adjustment = FloatField()  # Trend adjustment factor
    
    # Model Information
    model_name = StringField(default='linear_regression')
    model_version = StringField()
    training_accuracy = FloatField(min_value=0, max_value=1)
    
    # Actual vs Predicted (filled after the month ends)
    actual_amount = DecimalField(precision=2)
    prediction_accuracy = FloatField(min_value=0, max_value=1)
    
    # Status
    is_active = BooleanField(default=True)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    last_updated = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'budget_predictions',
        'indexes': [
            'user',
            ('user', 'category'),
            ('user', 'prediction_month', 'prediction_year'),
            'confidence_level',
            'created_at',
        ]
    }
    
    def update_actual_amount(self, actual_amount):
        """Update with actual amount after the month ends."""
        self.actual_amount = Decimal(str(actual_amount))
        
        # Calculate prediction accuracy
        if self.predicted_amount > 0:
            error_percentage = abs(float(self.actual_amount - self.predicted_amount)) / float(self.predicted_amount)
            self.prediction_accuracy = max(0, 1 - error_percentage)
        
        self.last_updated = datetime.utcnow()
        self.save()
    
    def is_high_confidence(self):
        """Check if prediction has high confidence."""
        return self.confidence_level and self.confidence_level >= 0.8
    
    def is_within_range(self):
        """Check if actual amount is within predicted range."""
        if not self.actual_amount:
            return None
        
        if self.prediction_range_low and self.prediction_range_high:
            return self.prediction_range_low <= self.actual_amount <= self.prediction_range_high
        
        return None
    
    def __str__(self):
        category_name = self.category.name if self.category else 'Overall'
        return f"Prediction: {self.user.username} - {category_name} - {self.prediction_month}/{self.prediction_year}"


class AIModelPerformance(Document):
    """Track AI model performance metrics."""
    
    model_name = StringField(required=True)
    model_version = StringField(required=True)
    model_type = StringField(
        choices=[
            ('categorization', 'Expense Categorization'),
            ('ocr', 'OCR Processing'),
            ('prediction', 'Budget Prediction'),
            ('pattern_analysis', 'Pattern Analysis'),
            ('anomaly_detection', 'Anomaly Detection')
        ],
        required=True
    )
    
    # Performance Metrics
    accuracy = FloatField(min_value=0, max_value=1)
    precision = FloatField(min_value=0, max_value=1)
    recall = FloatField(min_value=0, max_value=1)
    f1_score = FloatField(min_value=0, max_value=1)
    
    # Usage Statistics
    total_requests = IntField(default=0)
    successful_requests = IntField(default=0)
    failed_requests = IntField(default=0)
    average_response_time = FloatField()  # in seconds
    
    # Cost Tracking
    total_tokens_used = IntField(default=0)
    estimated_cost = DecimalField(precision=4, default=Decimal('0.0000'))
    
    # User Feedback
    user_acceptance_rate = FloatField(min_value=0, max_value=1)
    average_user_rating = FloatField(min_value=0, max_value=5)
    
    # Time Period
    evaluation_start_date = DateTimeField(required=True)
    evaluation_end_date = DateTimeField(required=True)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    last_updated = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'ai_model_performance',
        'indexes': [
            'model_name',
            'model_type',
            'evaluation_end_date',
            'accuracy',
            'user_acceptance_rate',
        ]
    }
    
    def update_metrics(self, **kwargs):
        """Update performance metrics."""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        self.last_updated = datetime.utcnow()
        self.save()
    
    def calculate_success_rate(self):
        """Calculate overall success rate."""
        if self.total_requests == 0:
            return 0
        return self.successful_requests / self.total_requests
    
    def __str__(self):
        return f"Performance: {self.model_name} v{self.model_version} - {self.model_type}"


class AITrainingData(Document):
    """Store training data for improving AI models."""
    
    # Data Source
    expense = ReferenceField('Expense')
    user = ReferenceField('UserProfile', required=True)
    
    # Input Data
    input_text = StringField(required=True)
    input_metadata = DictField()  # Additional context data
    
    # Expected Output
    expected_category = ReferenceField('ExpenseCategory')
    expected_values = DictField()  # Other expected outputs
    
    # Model Predictions
    model_predictions = DictField()  # Store predictions for comparison
    
    # Data Quality
    is_verified = BooleanField(default=False)
    verified_by = ReferenceField('UserProfile')
    quality_score = FloatField(min_value=0, max_value=1)
    
    # Usage
    is_used_for_training = BooleanField(default=False)
    training_sessions = ListField(StringField())  # Track which training sessions used this data
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    last_used = DateTimeField()
    
    # Indexing
    meta = {
        'collection': 'ai_training_data',
        'indexes': [
            'user',
            'expected_category',
            'is_verified',
            'is_used_for_training',
            'quality_score',
            'created_at',
        ]
    }
    
    def verify_data(self, verified_by, quality_score=1.0):
        """Mark training data as verified."""
        self.is_verified = True
        self.verified_by = verified_by
        self.quality_score = quality_score
        self.save()
    
    def use_for_training(self, training_session_id):
        """Mark data as used for training."""
        self.is_used_for_training = True
        if training_session_id not in self.training_sessions:
            self.training_sessions.append(training_session_id)
        self.last_used = datetime.utcnow()
        self.save()
    
    def __str__(self):
        return f"Training Data: {self.input_text[:50]}..."