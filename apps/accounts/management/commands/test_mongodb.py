"""
Django management command to test MongoDB connection and authentication
"""

from django.core.management.base import BaseCommand
import mongoengine
from mongoengine.connection import get_connection
from apps.accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Test MongoDB connection and authentication system'

    def handle(self, *args, **options):
        self.stdout.write('Testing MongoDB connection...')
        
        try:
            # Test 1: Basic connection
            connection = get_connection()
            connection.admin.command('ping')
            self.stdout.write(self.style.SUCCESS('✅ MongoDB connection successful'))
            
            # Test 2: List databases
            db_list = connection.admin.command('listDatabases')
            self.stdout.write(f'📊 Available databases: {[db["name"] for db in db_list["databases"]]}')
            
            # Test 3: Test default connection specifically
            default_conn = mongoengine.connection.get_connection()
            default_conn.admin.command('ping')
            self.stdout.write(self.style.SUCCESS('✅ Default connection available'))
            
            # Test 4: Count users
            try:
                user_count = UserProfile.objects.count()
                self.stdout.write(f'👥 Total users in database: {user_count}')
                
                # List first few users
                users = UserProfile.objects[:5]
                if users:
                    self.stdout.write('📋 Sample users:')
                    for user in users:
                        self.stdout.write(f'   - {user.username} ({user.email})')
                else:
                    self.stdout.write('📋 No users found in database')
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ Error querying users: {e}'))
            
            # Test 5: Create and authenticate a test user
            test_username = 'testuser_temp'
            test_password = 'testpass123'
            
            try:
                # Check if test user exists
                existing_user = UserProfile.objects(username=test_username).first()
                if existing_user:
                    self.stdout.write(f'🔍 Test user {test_username} already exists')
                    test_user = existing_user
                else:
                    # Create test user
                    test_user = UserProfile(
                        username=test_username,
                        email=f'{test_username}@test.com',
                        first_name='Test',
                        last_name='User'
                    )
                    test_user.set_password(test_password)
                    test_user.save()
                    self.stdout.write(self.style.SUCCESS(f'✅ Created test user: {test_username}'))
                
                # Test authentication
                if test_user.check_password(test_password):
                    self.stdout.write(self.style.SUCCESS('✅ Password verification successful'))
                else:
                    self.stdout.write(self.style.ERROR('❌ Password verification failed'))
                
                # Clean up test user
                test_user.delete()
                self.stdout.write('🗑️ Cleaned up test user')
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ Error testing user operations: {e}'))
                import traceback
                self.stdout.write(f'   Traceback: {traceback.format_exc()}')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ MongoDB connection failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')
            
        self.stdout.write('\n🔍 Testing authentication backend...')
        
        try:
            from apps.accounts.backends import MongoEngineBackend
            backend = MongoEngineBackend()
            
            # Test with non-existent user
            result = backend.authenticate(None, username='nonexistent', password='test')
            if result is None:
                self.stdout.write(self.style.SUCCESS('✅ Authentication correctly returns None for non-existent user'))
            else:
                self.stdout.write(self.style.ERROR('❌ Authentication should return None for non-existent user'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Authentication backend test failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')