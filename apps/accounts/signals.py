"""
Signal handlers for the accounts app.
Handles automatic setup for new UserProfiles.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.accounts.models import UserProfile
from apps.expenses.models import Expense, ExpenseCategory, Budget # Import necessary Expense models
from decimal import Decimal
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# NOTE: This function is typically defined elsewhere (e.g., in apps/expenses/management/commands)
# We will define a minimal version here for clarity, assuming it creates default categories.
def create_default_categories(user):
    """Placeholder to ensure default categories like 'Food' and 'Housing' exist."""
    
    # 1. Create default categories if they don't exist for this user
    default_categories = [
        {'name': 'Food & Dining', 'icon': 'fas fa-utensils', 'color': '#FF6B6B'},
        {'name': 'Groceries', 'icon': 'fas fa-shopping-basket', 'color': '#1DD1A1'},
        {'name': 'Housing', 'icon': 'fas fa-home', 'color': '#48DBFB'},
        {'name': 'Travel', 'icon': 'fas fa-plane', 'color': '#5F27CD'},
        {'name': 'Other', 'icon': 'fas fa-tag', 'color': '#95A5A6'},
    ]
    
    for cat_data in default_categories:
        if not ExpenseCategory.objects(user=user, name=cat_data['name']).first():
             ExpenseCategory.objects.create(
                user=user,
                name=cat_data['name'],
                slug=cat_data['name'].lower().replace(' ', '-').replace('&', 'and'),
                icon=cat_data['icon'],
                color=cat_data['color'],
                is_system=True # Mark as system-created default
            )
             
    # This is a safe function to keep, as users need categories to function.


def create_mock_expenses_for_user(user):
    """
    ❌ THIS FUNCTION NO LONGER CREATES EXPENSE DATA. 
    It is kept as a placeholder if other initial setup tasks were needed here.
    """
    # --------------------------------------------------------------------------
    # 🛑 CRITICAL FIX: REMOVED ALL CODE THAT CREATES SAMPLE EXPENSE DOCUMENTS
    # --------------------------------------------------------------------------
    logger.info(f"Skipping sample expense creation for new user: {user.username}")
    pass


@receiver(post_save, sender=UserProfile)
def setup_new_user_data(sender, instance, created, **kwargs):
    """
    Signal receiver that runs immediately after a UserProfile is created.
    """
    if created:
        # STEP 1: Create necessary categories (SAFE and RECOMMENDED)
        create_default_categories(instance) 
        
        # STEP 2: Create mock expenses (COMMENTED OUT/EMPTY)
        # This function call is what previously populated the dashboard.
        # It is now empty, ensuring the dashboard is clean.
        # If you find other functions called here that create expenses, remove them too.
        create_mock_expenses_for_user(instance) 
        
        # STEP 3: Create default budgets (if needed)
        # For a clean start, we skip creating default budgets too.
        
        logger.info(f"Initial setup complete for new user: {instance.username}. Dashboard is empty.")
