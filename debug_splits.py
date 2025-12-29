#!/usr/bin/env python
"""
Debug script to check split expenses in the database
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from apps.accounts.models import UserProfile
from apps.splitting.models import SplitExpense, SplitParticipant
from decimal import Decimal

def debug_splits():
    print("=== Debugging Split Expenses ===")
    
    # Try to get a user
    user = UserProfile.objects.first()
    if not user:
        print("No users found in database")
        return
    
    print(f"Found user: {user.username} ({user.email})")
    
    # Try to get split expenses for this user
    splits = SplitExpense.objects(created_by=user)
    print(f"Found {len(splits)} split expenses for user {user.username}")
    
    for split in splits:
        print(f"\nSplit ID: {split.id}")
        print(f"Title: {split.title}")
        print(f"Description: {split.description}")
        print(f"Total Amount: {split.total_amount}")
        print(f"Created At: {split.created_at}")
        print(f"Is Settled: {split.is_settled}")
        print(f"Participants Count: {len(split.participants)}")
        
        for i, participant in enumerate(split.participants):
            print(f"  Participant {i+1}: {participant.name} - ₹{participant.amount_owed} (Paid: {participant.is_settled})")

if __name__ == "__main__":
    debug_splits()