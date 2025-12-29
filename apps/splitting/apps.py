"""
Django app configuration for splitting app.
"""

from django.apps import AppConfig


class SplittingConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.splitting'
    verbose_name = 'Expense Splitting'
    
    def ready(self):
        """Import signals when app is ready."""
        try:
            import apps.splitting.signals
        except ImportError:
            pass