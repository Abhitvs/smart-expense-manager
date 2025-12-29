"""
Custom authentication backend for MongoEngine UserProfile with fallback
"""

from django.contrib.auth.backends import BaseBackend
try:
    from apps.accounts.models import UserProfile
    MONGODB_AVAILABLE = True
except Exception:
    MONGODB_AVAILABLE = False
    from apps.accounts.temp_models import get_temp_user, create_temp_user


class MongoEngineBackend(BaseBackend):
    """
    Custom authentication backend for MongoEngine UserProfile with fallback
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        if MONGODB_AVAILABLE:
            return self._authenticate_mongodb(request, username, password, **kwargs)
        else:
            return self._authenticate_temp(request, username, password, **kwargs)
    
    def _authenticate_mongodb(self, request, username=None, password=None, **kwargs):
        """Authenticate using MongoDB"""
        try:
            # Import here to avoid connection issues at module level
            import mongoengine
            from mongoengine.connection import get_connection
            
            # Verify MongoDB connection is available
            try:
                connection = get_connection()
                connection.admin.command('ping')
            except Exception as conn_error:
                print(f"❌ MongoDB connection not available during authentication: {conn_error}")
                print("🔄 Attempting to reconnect...")
                
                # Try to reconnect
                from django.conf import settings
                if hasattr(settings, 'MONGODB_CONNECTED') and not settings.MONGODB_CONNECTED:
                    print("⚠️ MongoDB was not properly connected at startup")
                    return None
                
                # Attempt reconnection
                try:
                    from config.settings.base import setup_mongodb
                    setup_mongodb()
                    connection = get_connection()
                    connection.admin.command('ping')
                    print("✅ MongoDB reconnected successfully")
                except Exception as reconnect_error:
                    print(f"❌ Failed to reconnect to MongoDB: {reconnect_error}")
                    return None
            
            # Try to find user by username or email
            user = UserProfile.objects(username=username).first()
            if not user:
                user = UserProfile.objects(email=username).first()
            
            if user and user.check_password(password):
                if user.is_active and not user.is_locked:
                    user.reset_login_attempts()
                    return DjangoUserWrapper(user)
                else:
                    if user.is_locked:
                        # Check if lock period has expired
                        from datetime import datetime
                        if user.locked_until and datetime.utcnow() > user.locked_until:
                            user.unlock_account()
                            user.reset_login_attempts()
                            return DjangoUserWrapper(user)
                        else:
                            print(f"⚠️ User {username} is still locked")
                    else:
                        print(f"⚠️ User {username} is inactive")
            else:
                # Increment login attempts for failed login
                if user:
                    user.increment_login_attempts()
                    print(f"❌ Invalid password for user {username}")
                else:
                    print(f"❌ User {username} not found")
                    
        except Exception as e:
            print(f"❌ MongoDB authentication error: {e}")
            print(f"   Error type: {type(e).__name__}")
            import traceback
            print(f"   Traceback: {traceback.format_exc()}")
        
        return None
    
    def _authenticate_temp(self, request, username=None, password=None, **kwargs):
        """Authenticate using temporary storage (development only)"""
        try:
            user = get_temp_user(username)
            if user and user.check_password(password):
                return DjangoUserWrapper(user)
        except Exception as e:
            print(f"Temp authentication error: {e}")
        
        return None
    
    def get_user(self, user_id):
        """Get user by ID - handle string IDs from MongoDB"""
        if MONGODB_AVAILABLE:
            try:
                # Verify MongoDB connection is available
                import mongoengine
                from mongoengine.connection import get_connection
                
                try:
                    connection = get_connection()
                    connection.admin.command('ping')
                except Exception as conn_error:
                    print(f"❌ MongoDB connection not available in get_user: {conn_error}")
                    return None
                
                # Handle both string and ObjectId formats
                if isinstance(user_id, str):
                    # MongoDB ObjectId stored as string in session
                    user = UserProfile.objects(id=user_id).first()
                else:
                    # Fallback for other formats
                    user = UserProfile.objects(id=str(user_id)).first()
                    
                if user:
                    return DjangoUserWrapper(user)
            except Exception as e:
                print(f"❌ Error in get_user: {e}")
        else:
            # For temp users, extract username from ID
            if isinstance(user_id, str) and user_id.startswith('temp_'):
                username = user_id.replace('temp_', '')
                user = get_temp_user(username)
                if user:
                    return DjangoUserWrapper(user)
        
        return None


class DjangoUserWrapper:
    """
    Wrapper to make MongoEngine UserProfile compatible with Django's auth system
    """
    
    def __init__(self, mongo_user):
        self.mongo_user = mongo_user
        
        # Safely get the ID
        try:
            if hasattr(mongo_user, 'id') and mongo_user.id:
                self.pk = str(mongo_user.id)
                self.id = str(mongo_user.id)
            else:
                # Fallback ID generation for new objects
                import uuid
                self.pk = str(uuid.uuid4())
                self.id = self.pk
        except Exception as e:
            print(f"Error getting user ID: {e}")
            import uuid
            self.pk = str(uuid.uuid4())
            self.id = self.pk
        
        # Safely get user attributes
        self.username = getattr(mongo_user, 'username', '')
        self.email = getattr(mongo_user, 'email', '')
        self.first_name = getattr(mongo_user, 'first_name', '') or ''
        self.last_name = getattr(mongo_user, 'last_name', '') or ''
        self.is_active = getattr(mongo_user, 'is_active', True)
        self.is_staff = False  # MongoEngine users are not Django staff by default
        self.is_superuser = False
        self.last_login = getattr(mongo_user, 'last_login', None)
        self.date_joined = getattr(mongo_user, 'created_at', None)
        
        # Create a fake Django-style _meta object for session handling
        self._meta = self._create_fake_meta()
    
    def _create_fake_meta(self):
        """
        Create a fake _meta object that mimics Django's model meta for session handling
        """
        class FakePrimaryKey:
            def value_to_string(self, obj):
                return str(obj.pk)
        
        class FakeMeta:
            pk = FakePrimaryKey()
        
        return FakeMeta()
    
    def __str__(self):
        return self.username or 'Anonymous'
    
    def __repr__(self):
        return f'<DjangoUserWrapper: {self.username}>'
    
    def get_full_name(self):
        if hasattr(self.mongo_user, 'get_full_name'):
            return self.mongo_user.get_full_name()
        elif self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        else:
            return self.username
    
    def get_short_name(self):
        return self.first_name or self.username
    
    def has_perm(self, perm, obj=None):
        return self.is_active
    
    def has_perms(self, perm_list, obj=None):
        return self.is_active
    
    def has_module_perms(self, app_label):
        return self.is_active
    
    def set_password(self, raw_password):
        if hasattr(self.mongo_user, 'set_password'):
            self.mongo_user.set_password(raw_password)
            if hasattr(self.mongo_user, 'save'):
                self.mongo_user.save()
    
    def check_password(self, raw_password):
        if hasattr(self.mongo_user, 'check_password'):
            return self.mongo_user.check_password(raw_password)
        return False
    
    def save(self, *args, **kwargs):
        if hasattr(self.mongo_user, 'save'):
            self.mongo_user.save()
    
    def get_session_auth_hash(self):
        """
        Return an HMAC of the password field for session invalidation.
        Required by Django's auth system.
        """
        from django.contrib.auth.hashers import make_password
        from django.utils.crypto import salted_hmac
        
        # Use the password hash as the base for session auth hash
        password_hash = getattr(self.mongo_user, 'password_hash', '')
        if password_hash:
            # Create a session auth hash similar to Django's implementation
            key_salt = "django.contrib.auth.models.AbstractBaseUser.get_session_auth_hash"
            return salted_hmac(key_salt, password_hash).hexdigest()
        else:
            # Fallback to a basic hash based on username and id
            key_salt = "django.contrib.auth.models.AbstractBaseUser.get_session_auth_hash"
            return salted_hmac(key_salt, f"{self.username}-{self.pk}").hexdigest()
    
    def get_username(self):
        """Return the username for this user."""
        return self.username
    
    @property
    def is_authenticated(self):
        """Always return True for authenticated users."""
        return True
    
    @property 
    def is_anonymous(self):
        """Always return False for authenticated users."""
        return False
    
    def __getattr__(self, name):
        # Fallback to mongo_user for any missing attributes
        # But handle the case where mongo_user might not have the attribute
        try:
            return getattr(self.mongo_user, name)
        except AttributeError:
            # Return None for missing attributes instead of raising an error
            return None