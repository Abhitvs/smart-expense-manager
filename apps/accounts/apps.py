"""
Django app configuration for accounts app.
"""

from django.apps import AppConfig
import mongoengine


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.accounts'
    
    def ready(self):
        """Initialize app when Django starts"""
        try:
            # Ensure MongoDB connection is established
            from django.conf import settings
            if hasattr(settings, 'MONGODB_SETTINGS'):
                # Test the connection
                mongoengine.connection.get_connection()
                print(f"✅ MongoDB connection verified for {self.name}")
        except Exception as e:
            print(f"⚠️ MongoDB connection issue in {self.name}: {e}")
            # Initialize connection if not already done
            try:
                from config.settings.base import setup_mongodb
                setup_mongodb()
            except:
                pass
    verbose_name = 'User Accounts'
    
    def ready(self):
        """Import signals when app is ready."""
        try:
            import apps.accounts.signals
        except ImportError:
            pass