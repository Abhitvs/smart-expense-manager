"""
Core models and utilities for Smart Expense Manager.
"""

from datetime import datetime
from mongoengine import (
    Document, EmbeddedDocument, StringField, DateTimeField,
    IntField, BooleanField, DictField, ListField,
    ReferenceField, DecimalField, FloatField
)
from utils.constants import NOTIFICATION_TYPES, PRIORITY_LEVELS, AI_INSIGHT_TYPES


class Notification(Document):
    """User notifications for various events."""
    
    user = ReferenceField('UserProfile', required=True)
    title = StringField(required=True, max_length=100)
    message = StringField(required=True, max_length=300)
    notification_type = StringField(
        required=True, 
        choices=NOTIFICATION_TYPES,
        default='general'
    )
    
    # Reference to related objects
    related_object_id = StringField(max_length=24)  # ObjectId string
    related_object_type = StringField(max_length=50)  # Model name
    
    # Notification Status
    is_read = BooleanField(default=False)
    is_dismissed = BooleanField(default=False)
    
    # Priority and Metadata
    priority = StringField(choices=PRIORITY_LEVELS, default='medium')
    action_url = StringField(max_length=200)  # URL for notification action
    action_text = StringField(max_length=50)  # Text for action button
    
    # Timing
    created_at = DateTimeField(default=datetime.utcnow)
    read_at = DateTimeField()
    expires_at = DateTimeField()
    
    # Delivery Status
    email_sent = BooleanField(default=False)
    push_sent = BooleanField(default=False)
    
    # Indexing
    meta = {
        'collection': 'notifications',
        'indexes': [
            'user',
            ('user', 'is_read'),
            ('user', 'created_at'),
            'notification_type',
            'expires_at',
            'priority',
        ]
    }
    
    def mark_as_read(self):
        """Mark notification as read."""
        self.is_read = True
        self.read_at = datetime.utcnow()
        self.save()
    
    def is_expired(self):
        """Check if notification is expired."""
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False
    
    def __str__(self):
        return f"{self.user.username}: {self.title}"


class AIInsight(Document):
    """AI-generated insights and recommendations."""
    
    user = ReferenceField('UserProfile', required=True)
    insight_type = StringField(
        required=True,
        choices=AI_INSIGHT_TYPES,
        default='spending_pattern'
    )
    
    # Content
    title = StringField(required=True, max_length=150)
    content = StringField(required=True, max_length=500)
    summary = StringField(max_length=200)  # Short summary for cards
    
    # AI Metadata
    confidence_score = FloatField(min_value=0, max_value=1)
    model_version = StringField(max_length=50)
    generated_by = StringField(default='openai', max_length=50)
    
    # Related Data
    category = StringField(max_length=50)  # Related expense category
    time_period = StringField(max_length=50)  # Time period analyzed
    amount_involved = DecimalField(precision=2)  # Amount related to insight
    metadata = DictField()  # Flexible data storage for analysis details
    
    # Status
    is_read = BooleanField(default=False)
    is_dismissed = BooleanField(default=False)
    is_actionable = BooleanField(default=True)
    priority = StringField(choices=PRIORITY_LEVELS, default='medium')
    
    # Actions
    suggested_actions = ListField(StringField(max_length=200))
    action_taken = BooleanField(default=False)
    user_feedback = StringField(max_length=200)  # User's response to insight
    
    # Timing
    created_at = DateTimeField(default=datetime.utcnow)
    read_at = DateTimeField()
    expires_at = DateTimeField()
    
    # Indexing
    meta = {
        'collection': 'ai_insights',
        'indexes': [
            'user',
            ('user', 'insight_type'),
            ('user', 'is_read'),
            ('user', 'created_at'),
            'confidence_score',
            'priority',
            'category',
        ]
    }
    
    def mark_as_read(self):
        """Mark insight as read."""
        self.is_read = True
        self.read_at = datetime.utcnow()
        self.save()
    
    def take_action(self, feedback=None):
        """Mark action as taken with optional feedback."""
        self.action_taken = True
        if feedback:
            self.user_feedback = feedback
        self.save()
    
    def is_high_confidence(self):
        """Check if insight has high confidence score."""
        return self.confidence_score and self.confidence_score >= 0.8
    
    def __str__(self):
        return f"{self.user.username}: {self.title}"


class UserActivity(Document):
    """Track user activities for analytics and security."""
    
    user = ReferenceField('UserProfile', required=True)
    activity_type = StringField(required=True, max_length=50)
    description = StringField(required=True, max_length=200)
    
    # Context Information
    ip_address = StringField(max_length=45)
    user_agent = StringField(max_length=500)
    device_type = StringField(max_length=20)
    location = StringField(max_length=100)
    
    # Related Objects
    related_object_id = StringField(max_length=24)
    related_object_type = StringField(max_length=50)
    
    # Additional Data
    metadata = DictField()  # Flexible storage for activity-specific data
    
    # Status
    is_suspicious = BooleanField(default=False)
    flagged_reason = StringField(max_length=200)
    
    # Timing
    created_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'user_activities',
        'indexes': [
            'user',
            ('user', 'activity_type'),
            ('user', 'created_at'),
            'activity_type',
            'is_suspicious',
            'created_at',
        ]
    }
    
    @classmethod
    def log_activity(cls, user, activity_type, description, **kwargs):
        """Log a new user activity."""
        activity = cls(
            user=user,
            activity_type=activity_type,
            description=description,
            **kwargs
        )
        activity.save()
        return activity
    
    def flag_as_suspicious(self, reason):
        """Flag activity as suspicious."""
        self.is_suspicious = True
        self.flagged_reason = reason
        self.save()
    
    def __str__(self):
        return f"{self.user.username}: {self.activity_type} - {self.description}"


class SystemSettings(Document):
    """System-wide settings and configuration."""
    
    key = StringField(required=True, unique=True, max_length=100)
    value = StringField(required=True, max_length=1000)
    description = StringField(max_length=300)
    
    # Metadata
    category = StringField(max_length=50, default='general')
    is_active = BooleanField(default=True)
    is_public = BooleanField(default=False)  # Can be accessed by non-admin users
    
    # Version Control
    version = IntField(default=1)
    previous_value = StringField(max_length=1000)
    updated_by = ReferenceField('UserProfile')
    
    # Timing
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'system_settings',
        'indexes': [
            'key',
            'category',
            'is_active',
            'is_public',
        ]
    }
    
    @classmethod
    def get_setting(cls, key, default=None):
        """Get a system setting value."""
        try:
            setting = cls.objects(key=key, is_active=True).first()
            return setting.value if setting else default
        except:
            return default
    
    @classmethod
    def set_setting(cls, key, value, description=None, category='general', updated_by=None):
        """Set a system setting value."""
        setting = cls.objects(key=key).first()
        
        if setting:
            setting.previous_value = setting.value
            setting.value = value
            setting.version += 1
            if description:
                setting.description = description
            if updated_by:
                setting.updated_by = updated_by
            setting.updated_at = datetime.utcnow()
        else:
            setting = cls(
                key=key,
                value=value,
                description=description or f"Setting for {key}",
                category=category,
                updated_by=updated_by
            )
        
        setting.save()
        return setting
    
    def __str__(self):
        return f"{self.key}: {self.value}"


class AppVersion(Document):
    """Track application versions and updates."""
    
    version = StringField(required=True, unique=True, max_length=20)
    release_date = DateTimeField(required=True)
    description = StringField(max_length=500)
    
    # Version Details
    major = IntField(required=True)
    minor = IntField(required=True)
    patch = IntField(required=True)
    
    # Release Information
    is_stable = BooleanField(default=True)
    is_current = BooleanField(default=False)
    download_url = StringField(max_length=200)
    
    # Features and Changes
    new_features = ListField(StringField(max_length=200))
    bug_fixes = ListField(StringField(max_length=200))
    breaking_changes = ListField(StringField(max_length=200))
    
    # Statistics
    download_count = IntField(default=0)
    user_rating = FloatField(min_value=0, max_value=5)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'app_versions',
        'indexes': [
            'version',
            'release_date',
            'is_current',
            'is_stable',
        ]
    }
    
    @classmethod
    def get_current_version(cls):
        """Get the current active version."""
        return cls.objects(is_current=True).first()
    
    @classmethod
    def create_version(cls, version_string, description=None, **kwargs):
        """Create a new version from version string (e.g., '1.2.3')."""
        parts = version_string.split('.')
        if len(parts) != 3:
            raise ValueError("Version must be in format 'major.minor.patch'")
        
        major, minor, patch = map(int, parts)
        
        # Mark previous version as not current
        cls.objects(is_current=True).update(is_current=False)
        
        version = cls(
            version=version_string,
            major=major,
            minor=minor,
            patch=patch,
            description=description or f"Version {version_string}",
            is_current=True,
            release_date=datetime.utcnow(),
            **kwargs
        )
        version.save()
        return version
    
    def __str__(self):
        return f"v{self.version}"