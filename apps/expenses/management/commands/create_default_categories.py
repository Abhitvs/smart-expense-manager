"""
Management command to create default categories for users
"""

from django.core.management.base import BaseCommand
from django.utils.text import slugify
from apps.accounts.models import UserProfile
from apps.expenses.models import ExpenseCategory


class Command(BaseCommand):
    help = 'Create default expense categories for all users or a specific user'

    def add_arguments(self, parser):
        parser.add_argument(
            '--user',
            type=str,
            help='Email or username of specific user to create categories for'
        )

    def handle(self, *args, **options):
        default_categories = [
            {
                'name': 'Food & Dining',
                'description': 'Groceries, restaurants, and dining expenses',
                'color': '#FF6B6B',
                'icon': 'fas fa-utensils'
            },
            {
                'name': 'Transportation',
                'description': 'Fuel, public transport, and vehicle expenses',
                'color': '#4ECDC4',
                'icon': 'fas fa-car'
            },
            {
                'name': 'Shopping',
                'description': 'Clothes, electronics, and general shopping',
                'color': '#45B7D1',
                'icon': 'fas fa-shopping-bag'
            },
            {
                'name': 'Bills & Utilities',
                'description': 'Electricity, water, internet, phone bills',
                'color': '#FFA07A',
                'icon': 'fas fa-file-invoice-dollar'
            },
            {
                'name': 'Healthcare',
                'description': 'Medical expenses, pharmacy, and health insurance',
                'color': '#98D8C8',
                'icon': 'fas fa-heartbeat'
            },
            {
                'name': 'Entertainment',
                'description': 'Movies, games, subscriptions, and leisure',
                'color': '#F7DC6F',
                'icon': 'fas fa-gamepad'
            },
            {
                'name': 'Education',
                'description': 'Books, courses, and educational expenses',
                'color': '#BB8FCE',
                'icon': 'fas fa-graduation-cap'
            },
            {
                'name': 'Travel',
                'description': 'Vacation, business trips, and travel expenses',
                'color': '#85C1E9',
                'icon': 'fas fa-plane'
            },
            {
                'name': 'Home & Garden',
                'description': 'Home improvement, furniture, and garden supplies',
                'color': '#82E0AA',
                'icon': 'fas fa-home'
            },
            {
                'name': 'Personal Care',
                'description': 'Salon, spa, personal hygiene, and beauty',
                'color': '#F8C471',
                'icon': 'fas fa-spa'
            }
        ]

        if options['user']:
            # Create categories for specific user
            try:
                user = UserProfile.objects(email=options['user']).first()
                if not user:
                    user = UserProfile.objects(username=options['user']).first()
                
                if not user:
                    self.stdout.write(
                        self.style.ERROR(f'User {options["user"]} not found')
                    )
                    return
                
                users = [user]
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error finding user: {e}')
                )
                return
        else:
            # Create categories for all users
            users = UserProfile.objects()

        total_created = 0
        for user in users:
            user_created = 0
            for category_data in default_categories:
                # Check if category already exists
                existing = ExpenseCategory.objects(
                    user=user,
                    name=category_data['name']
                ).first()
                
                if not existing:
                    category = ExpenseCategory(
                        user=user,
                        slug=slugify(category_data['name']),
                        **category_data
                    )
                    category.save()
                    user_created += 1
                    total_created += 1
            
            if user_created > 0:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Created {user_created} categories for user {user.email}'
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {total_created} default categories'
            )
        )