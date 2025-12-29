"""
User account models for Smart Expense Manager.
MongoEngine models for user profiles, contacts, and authentication.
"""

from datetime import datetime
from mongoengine import (
    Document, EmbeddedDocument, StringField, EmailField, 
    BooleanField, DateTimeField, FileField, ReferenceField,
    ListField, EmbeddedDocumentField, IntField, DecimalField,
    DictField
)
from django.contrib.auth.hashers import make_password, check_password
from utils.validators import validate_phone_number, validate_username
from utils.constants import DEFAULT_USER_PREFERENCES


class UserPreferences(EmbeddedDocument):
    """User preferences embedded document."""
    currency = StringField(default='INR', max_length=3)
    date_format = StringField(default='DD/MM/YYYY', max_length=20)
    theme = StringField(default='light', choices=['light', 'dark'])
    language = StringField(default='en', max_length=5)
    
    # Notification preferences
    email_notifications = BooleanField(default=True)
    push_notifications = BooleanField(default=True)
    split_request_notifications = BooleanField(default=True)
    budget_alert_notifications = BooleanField(default=True)
    spending_insight_notifications = BooleanField(default=True)
    
    # Privacy settings
    profile_visibility = StringField(default='friends', choices=['public', 'friends', 'private'])
    expense_visibility = StringField(default='private', choices=['public', 'friends', 'private'])
    
    # Display preferences
    dashboard_cards = ListField(StringField(), default=['overview', 'recent_expenses', 'budget_status', 'insights'])
    items_per_page = IntField(default=20, min_value=10, max_value=100)


class UserProfile(Document):
    """User profile document for authentication and profile management."""
    
    # Basic Information
    username = StringField(required=True, unique=True, max_length=30, validation=validate_username)
    email = EmailField(required=True, unique=True)
    password_hash = StringField(required=True, max_length=128)
    
    # Personal Information
    first_name = StringField(max_length=50)
    last_name = StringField(max_length=50)
    phone = StringField(max_length=15, validation=validate_phone_number)
    date_of_birth = DateTimeField()
    
    # Profile Media
    avatar = FileField()  # GridFS for profile pictures
    
    # Account Status
    is_active = BooleanField(default=True)
    is_verified = BooleanField(default=False)
    email_verified = BooleanField(default=False)
    phone_verified = BooleanField(default=False)
    
    # User Preferences
    preferences = EmbeddedDocumentField(UserPreferences, default=UserPreferences)
    
    # Security
    last_login = DateTimeField()
    login_attempts = IntField(default=0)
    is_locked = BooleanField(default=False)
    locked_until = DateTimeField()
    
    # Financial Information (Optional)
    monthly_income = DecimalField(precision=2, min_value=0)
    financial_goals = DictField()
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    last_activity = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'user_profiles',
        'indexes': [
            'email',
            'username',
            'phone',
            'created_at',
            'last_activity',
            ('email', 'is_active'),
        ]
    }
    
    def set_password(self, raw_password):
        """Set password with hashing."""
        self.password_hash = make_password(raw_password)
        self.updated_at = datetime.utcnow()
    
    def check_password(self, raw_password):
        """Check password against hash."""
        return check_password(raw_password, self.password_hash)
    
    def get_full_name(self):
        """Get user's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        else:
            return self.username
    
    def get_display_name(self):
        """Get display name for UI."""
        return self.get_full_name()
    
    def is_authenticated(self):
        """Check if user is authenticated."""
        return self.is_active and not self.is_locked
    
    def update_last_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.utcnow()
        self.save()
    
    def lock_account(self, duration_minutes=30):
        """Lock user account for security."""
        from datetime import timedelta
        self.is_locked = True
        self.locked_until = datetime.utcnow() + timedelta(minutes=duration_minutes)
        self.save()
    
    def unlock_account(self):
        """Unlock user account."""
        self.is_locked = False
        self.locked_until = None
        self.login_attempts = 0
        self.save()
    
    def increment_login_attempts(self):
        """Increment failed login attempts."""
        self.login_attempts += 1
        if self.login_attempts >= 5:
            self.lock_account()
        self.save()
    
    def reset_login_attempts(self):
        """Reset login attempts after successful login."""
        self.login_attempts = 0
        self.last_login = datetime.utcnow()
        self.update_last_activity()
        self.save()
    
    def __str__(self):
        return f"{self.username} ({self.email})"


class ContactInfo(EmbeddedDocument):
    """Contact information embedded document."""
    name = StringField(required=True, max_length=100)
    phone = StringField(max_length=15, validation=validate_phone_number)
    email = EmailField()
    is_app_user = BooleanField(default=False)
    app_user_ref = ReferenceField('UserProfile')  # Reference if they're an app user
    avatar_url = StringField()  # URL for contact avatar


class Contact(Document):
    """User contacts for expense splitting."""
    
    user = ReferenceField('UserProfile', required=True)
    contact_info = EmbeddedDocumentField(ContactInfo, required=True)
    
    # Relationship Information
    nickname = StringField(max_length=50)  # Custom name for the contact
    relationship = StringField(max_length=30)  # friend, family, colleague, etc.
    notes = StringField(max_length=200)
    
    # Interaction History
    total_splits = IntField(default=0)
    total_amount_split = DecimalField(precision=2, default=0)
    last_interaction = DateTimeField()
    
    # Contact Status
    is_favorite = BooleanField(default=False)
    is_blocked = BooleanField(default=False)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'contacts',
        'indexes': [
            'user',
            ('user', 'contact_info.name'),
            ('user', 'contact_info.phone'),
            ('user', 'contact_info.email'),
            ('user', 'is_favorite'),
            'created_at',
        ]
    }
    
    def get_display_name(self):
        """Get display name for the contact."""
        if self.nickname:
            return self.nickname
        return self.contact_info.name
    
    def get_contact_method(self):
        """Get primary contact method (phone or email)."""
        if self.contact_info.phone:
            return self.contact_info.phone
        return self.contact_info.email
    
    def update_interaction(self, amount=None):
        """Update interaction statistics."""
        self.last_interaction = datetime.utcnow()
        self.total_splits += 1
        if amount:
            self.total_amount_split += amount
        self.updated_at = datetime.utcnow()
        self.save()
    
    def __str__(self):
        return f"{self.user.username} -> {self.get_display_name()}"


class UserSession(Document):
    """User session management for enhanced security."""
    
    user = ReferenceField('UserProfile', required=True)
    session_key = StringField(required=True, unique=True, max_length=40)
    ip_address = StringField(max_length=45)  # Support IPv6
    user_agent = StringField(max_length=500)
    location = StringField(max_length=100)  # City, Country
    
    # Session Status
    is_active = BooleanField(default=True)
    created_at = DateTimeField(default=datetime.utcnow)
    last_activity = DateTimeField(default=datetime.utcnow)
    expires_at = DateTimeField()
    
    # Device Information
    device_type = StringField(max_length=20)  # mobile, desktop, tablet
    browser = StringField(max_length=50)
    os = StringField(max_length=50)
    
    # Indexing
    meta = {
        'collection': 'user_sessions',
        'indexes': [
            'user',
            'session_key',
            'created_at',
            'expires_at',
            ('user', 'is_active'),
        ]
    }
    
    def is_expired(self):
        """Check if session is expired."""
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False
    
    def extend_session(self, hours=24):
        """Extend session expiration."""
        from datetime import timedelta
        self.expires_at = datetime.utcnow() + timedelta(hours=hours)
        self.last_activity = datetime.utcnow()
        self.save()
    
    def terminate(self):
        """Terminate the session."""
        self.is_active = False
        self.save()
    
    def __str__(self):
        return f"{self.user.username} - {self.device_type} ({self.created_at})"


class PasswordResetToken(Document):
    """Password reset token management."""
    
    user = ReferenceField('UserProfile', required=True)
    token = StringField(required=True, unique=True, max_length=64)
    created_at = DateTimeField(default=datetime.utcnow)
    expires_at = DateTimeField(required=True)
    is_used = BooleanField(default=False)
    ip_address = StringField(max_length=45)
    
    # Indexing
    meta = {
        'collection': 'password_reset_tokens',
        'indexes': [
            'user',
            'token',
            'expires_at',
            'created_at',
        ]
    }
    
    def is_expired(self):
        """Check if token is expired."""
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self):
        """Check if token is valid (not used and not expired)."""
        return not self.is_used and not self.is_expired()
    
    def use_token(self):
        """Mark token as used."""
        self.is_used = True
        self.save()
    
    @classmethod
    def create_token(cls, user, hours=1):
        """Create a new password reset token."""
        import secrets
        from datetime import timedelta
        
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=hours)
        
        reset_token = cls(
            user=user,
            token=token,
            expires_at=expires_at
        )
        reset_token.save()
        return reset_token
    
    def __str__(self):
        return f"Reset token for {self.user.username}"


class EmailVerificationToken(Document):
    """Email verification token management."""
    
    user = ReferenceField('UserProfile', required=True)
    token = StringField(required=True, unique=True, max_length=64)
    email = EmailField(required=True)  # Email to be verified
    created_at = DateTimeField(default=datetime.utcnow)
    expires_at = DateTimeField(required=True)
    is_used = BooleanField(default=False)
    
    # Indexing
    meta = {
        'collection': 'email_verification_tokens',
        'indexes': [
            'user',
            'token',
            'expires_at',
            'email',
        ]
    }
    
    def is_expired(self):
        """Check if token is expired."""
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self):
        """Check if token is valid."""
        return not self.is_used and not self.is_expired()
    
    def verify_email(self):
        """Mark email as verified."""
        self.is_used = True
        self.user.email_verified = True
        self.user.save()
        self.save()
    
    @classmethod
    def create_token(cls, user, hours=24):
        """Create a new email verification token."""
        import secrets
        from datetime import timedelta
        
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=hours)
        
        verification_token = cls(
            user=user,
            email=user.email,
            token=token,
            expires_at=expires_at
        )
        verification_token.save()
        return verification_token
    
    def __str__(self):
        return f"Email verification for {self.user.username}"