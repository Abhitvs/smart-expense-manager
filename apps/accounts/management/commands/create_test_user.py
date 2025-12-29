"""
Django management command to create a test user for login testing
"""

from django.core.management.base import BaseCommand
from apps.accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Create a test user for login testing'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, default='testuser', help='Username for test user')
        parser.add_argument('--password', type=str, default='testpass123', help='Password for test user')
        parser.add_argument('--email', type=str, default='test@example.com', help='Email for test user')

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        email = options['email']
        
        try:
            # Check if user already exists
            existing_user = UserProfile.objects(username=username).first()
            if existing_user:
                self.stdout.write(self.style.WARNING(f'User {username} already exists'))
                return
            
            # Create new user
            user = UserProfile(
                username=username,
                email=email,
                first_name='Test',
                last_name='User',
                is_active=True
            )
            user.set_password(password)
            user.save()
            
            self.stdout.write(self.style.SUCCESS(f'✅ Created test user: {username}'))
            self.stdout.write(f'   Email: {email}')
            self.stdout.write(f'   Password: {password}')
            self.stdout.write(f'   You can now login at http://127.0.0.1:8000/accounts/login/')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error creating user: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')