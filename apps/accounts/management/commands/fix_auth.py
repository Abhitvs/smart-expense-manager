"""
Django management command to test and fix authentication issues
"""

from django.core.management.base import BaseCommand
import mongoengine
from mongoengine.connection import get_connection
from apps.accounts.models import UserProfile
from apps.accounts.backends import MongoEngineBackend


class Command(BaseCommand):
    help = 'Test and fix authentication issues'

    def add_arguments(self, parser):
        parser.add_argument('--create-user', action='store_true',
                          help='Create a test user for authentication testing')
        parser.add_argument('--test-auth', action='store_true',
                          help='Test authentication with existing users')
        parser.add_argument('--clear-users', action='store_true',
                          help='Clear all test users')

    def handle(self, *args, **options):
        self.stdout.write('🔧 Testing and fixing authentication issues...\n')
        
        # Check MongoDB connection first
        try:
            connection = get_connection()
            connection.admin.command('ping')
            self.stdout.write(self.style.SUCCESS('✅ MongoDB connection active'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ MongoDB connection failed: {e}'))
            return
        
        if options['clear_users']:
            self.clear_test_users()
        
        if options['create_user']:
            self.create_test_users()
        
        if options['test_auth']:
            self.test_authentication()
        
        # Always run basic tests
        self.test_user_operations()
    
    def clear_test_users(self):
        """Clear test users from database"""
        self.stdout.write('🗑️ Clearing test users...')
        try:
            # Delete test users
            deleted_count = UserProfile.objects(username__in=['testuser', 'webtest', 'authtest']).delete()
            self.stdout.write(f'🗑️ Deleted {deleted_count} test users')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error clearing users: {e}'))
    
    def create_test_users(self):
        """Create test users for authentication testing"""
        self.stdout.write('👤 Creating test users...')
        
        test_users = [
            {
                'username': 'testuser',
                'email': 'testuser@example.com',
                'password': 'testpass123',
                'first_name': 'Test',
                'last_name': 'User'
            },
            {
                'username': 'webtest',
                'email': 'webtest@example.com',
                'password': 'webtest123',
                'first_name': 'Web',
                'last_name': 'Test'
            },
            {
                'username': 'authtest',
                'email': 'authtest@example.com',
                'password': 'authtest123',
                'first_name': 'Auth',
                'last_name': 'Test'
            }
        ]
        
        for user_data in test_users:
            try:
                # Check if user exists
                existing = UserProfile.objects(username=user_data['username']).first()
                if existing:
                    existing.delete()
                
                # Create new user
                user = UserProfile(
                    username=user_data['username'],
                    email=user_data['email'],
                    first_name=user_data['first_name'],
                    last_name=user_data['last_name'],
                    is_active=True
                )
                user.set_password(user_data['password'])
                user.save()
                
                # Verify it was saved
                saved_user = UserProfile.objects(username=user_data['username']).first()
                if saved_user:
                    self.stdout.write(self.style.SUCCESS(f'✅ Created user: {user_data["username"]} ({user_data["email"]})'))
                else:
                    self.stdout.write(self.style.ERROR(f'❌ Failed to save user: {user_data["username"]}'))
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ Error creating user {user_data["username"]}: {e}'))
    
    def test_authentication(self):
        """Test authentication backend with test users"""
        self.stdout.write('\n🔐 Testing authentication backend...')
        
        backend = MongoEngineBackend()
        
        # Test cases
        test_cases = [
            ('testuser', 'testpass123', True),
            ('webtest', 'webtest123', True),
            ('authtest', 'authtest123', True),
            ('testuser', 'wrongpass', False),
            ('nonexistent', 'anypass', False),
        ]
        
        for username, password, should_succeed in test_cases:
            try:
                user = backend.authenticate(None, username=username, password=password)
                
                if should_succeed and user:
                    self.stdout.write(self.style.SUCCESS(f'✅ Authentication successful: {username}'))
                elif not should_succeed and not user:
                    self.stdout.write(self.style.SUCCESS(f'✅ Authentication correctly failed: {username}'))
                elif should_succeed and not user:
                    self.stdout.write(self.style.ERROR(f'❌ Authentication failed unexpectedly: {username}'))
                else:
                    self.stdout.write(self.style.ERROR(f'❌ Authentication succeeded unexpectedly: {username}'))
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ Authentication error for {username}: {e}'))
    
    def test_user_operations(self):
        """Test basic user operations"""
        self.stdout.write('\n📊 Testing user operations...')
        
        try:
            # Count total users
            total_users = UserProfile.objects.count()
            self.stdout.write(f'👥 Total users in database: {total_users}')
            
            # List all users
            users = UserProfile.objects.only('username', 'email', 'is_active')
            if users:
                self.stdout.write('📋 Users in database:')
                for user in users:
                    status = '✅' if user.is_active else '❌'
                    self.stdout.write(f'   {status} {user.username} ({user.email})')
            else:
                self.stdout.write('📋 No users found in database')
            
            # Test user creation and deletion
            test_username = 'temp_operation_test'
            
            # Create temporary user
            temp_user = UserProfile(
                username=test_username,
                email=f'{test_username}@test.com',
                first_name='Temp',
                last_name='Test',
                is_active=True
            )
            temp_user.set_password('temp123')
            temp_user.save()
            
            # Verify creation
            found_user = UserProfile.objects(username=test_username).first()
            if found_user:
                self.stdout.write(self.style.SUCCESS(f'✅ User creation test passed'))
                
                # Test password verification
                if found_user.check_password('temp123'):
                    self.stdout.write(self.style.SUCCESS(f'✅ Password verification test passed'))
                else:
                    self.stdout.write(self.style.ERROR(f'❌ Password verification test failed'))
                
                # Clean up
                found_user.delete()
                self.stdout.write('🗑️ Cleaned up temporary user')
            else:
                self.stdout.write(self.style.ERROR(f'❌ User creation test failed'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ User operations test failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')