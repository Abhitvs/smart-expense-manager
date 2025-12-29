"""
Management command to fix MongoDB indexes
"""

from django.core.management.base import BaseCommand
from apps.expenses.models import ExpenseCategory


class Command(BaseCommand):
    help = 'Fix MongoDB indexes by dropping and recreating collections'

    def handle(self, *args, **options):
        try:
            # Drop the collection to reset indexes
            ExpenseCategory.drop_collection()
            self.stdout.write(
                self.style.SUCCESS('Dropped ExpenseCategory collection and indexes')
            )
            
            # The indexes will be recreated automatically when we access the model
            # Let's trigger that by calling ensure_indexes
            ExpenseCategory.ensure_indexes()
            self.stdout.write(
                self.style.SUCCESS('Recreated indexes for ExpenseCategory')
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error fixing indexes: {e}')
            )