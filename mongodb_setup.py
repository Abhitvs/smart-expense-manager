"""
MongoDB setup script for Smart Expense Manager.
This script creates indexes and initial data for the MongoDB database.
"""

import os
import sys
import django
from datetime import datetime

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

import mongoengine
from utils.constants import EXPENSE_CATEGORIES

def create_indexes():
    """Create database indexes for better performance."""
    print("Creating database indexes...")
    
    try:
        # Create indexes for better query performance
        from apps.accounts.models import UserProfile
        from apps.expenses.models import Expense, ExpenseCategory
        from apps.splitting.models import SplitExpense
        
        # User Profile indexes
        UserProfile.create_index([("email", 1)], unique=True)
        UserProfile.create_index([("username", 1)], unique=True)
        UserProfile.create_index([("phone", 1)])
        UserProfile.create_index([("created_at", -1)])
        
        # Expense indexes
        Expense.create_index([("user", 1), ("date", -1)])
        Expense.create_index([("user", 1), ("category", 1)])
        Expense.create_index([("user", 1), ("amount", -1)])
        Expense.create_index([("date", -1)])
        Expense.create_index([("created_at", -1)])
        
        # Category indexes
        ExpenseCategory.create_index([("name", 1)], unique=True)
        ExpenseCategory.create_index([("slug", 1)], unique=True)
        
        # Split Expense indexes
        SplitExpense.create_index([("expense", 1)])
        SplitExpense.create_index([("created_by", 1), ("created_at", -1)])
        SplitExpense.create_index([("is_settled", 1)])
        
        print("✅ Database indexes created successfully!")
        
    except Exception as e:
        print(f"❌ Error creating indexes: {e}")

def create_expense_categories():
    """Create default expense categories."""
    print("Creating expense categories...")
    
    try:
        from apps.expenses.models import ExpenseCategory
        
        for category_data in EXPENSE_CATEGORIES:
            category, created = ExpenseCategory.objects.get_or_create(
                name=category_data['name'],
                defaults={
                    'slug': category_data['slug'],
                    'icon': category_data['icon'],
                    'color': category_data['color'],
                    'description': category_data['description'],
                    'is_active': True,
                    'created_at': datetime.utcnow()
                }
            )
            
            if created:
                print(f"✅ Created category: {category.name}")
            else:
                print(f"⚪ Category already exists: {category.name}")
        
        print("✅ Expense categories setup completed!")
        
    except Exception as e:
        print(f"❌ Error creating categories: {e}")

def create_sample_user():
    """Create a sample user for testing."""
    print("Creating sample user...")
    
    try:
        from apps.accounts.models import UserProfile
        from django.contrib.auth.hashers import make_password
        
        # Check if sample user already exists
        existing_user = UserProfile.objects(email='demo@smartexpense.com').first()
        if existing_user:
            print("⚪ Sample user already exists")
            return
        
        # Create sample user
        sample_user = UserProfile(
            username='demouser',
            email='demo@smartexpense.com',
            password_hash=make_password('demo123'),
            phone='+919876543210',
            first_name='Demo',
            last_name='User',
            is_active=True,
            created_at=datetime.utcnow()
        )
        sample_user.save()
        
        print("✅ Sample user created successfully!")
        print("   Email: demo@smartexpense.com")
        print("   Password: demo123")
        
    except Exception as e:
        print(f"❌ Error creating sample user: {e}")

def setup_mongodb():
    """Main setup function."""
    print("🚀 Starting MongoDB setup for Smart Expense Manager...")
    print("=" * 60)
    
    try:
        # Test MongoDB connection
        print("Testing MongoDB connection...")
        mongoengine.connection.get_db()
        print("✅ MongoDB connection successful!")
        
        # Create indexes
        create_indexes()
        
        # Create expense categories
        create_expense_categories()
        
        # Create sample user
        create_sample_user()
        
        print("=" * 60)
        print("🎉 MongoDB setup completed successfully!")
        print("\nNext steps:")
        print("1. Run: python manage.py runserver")
        print("2. Open: http://localhost:8000")
        print("3. Login with: demo@smartexpense.com / demo123")
        
    except Exception as e:
        print(f"❌ MongoDB setup failed: {e}")
        print("\nPlease ensure:")
        print("1. MongoDB is running")
        print("2. Database connection string is correct in .env file")
        print("3. All required packages are installed")

if __name__ == '__main__':
    setup_mongodb()