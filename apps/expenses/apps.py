"""
Django app configuration for expenses app.
"""

from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.expenses'
    verbose_name = 'Expenses'
    
    def ready(self):
        """Import signals when app is ready."""
        try:
            import apps.expenses.signals
        except ImportError:
            pass