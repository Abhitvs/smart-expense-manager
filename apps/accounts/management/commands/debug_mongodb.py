"""
Django management command to debug and fix MongoDB connection issues
"""

from django.core.management.base import BaseCommand
import mongoengine
from mongoengine.connection import get_connection
import pymongo


class Command(BaseCommand):
    help = 'Debug MongoDB connection and fix data persistence issues'

    def handle(self, *args, **options):
        self.stdout.write('🔍 Debugging MongoDB connection issues...\n')
        
        # Test 1: Check if MongoDB service is running
        self.stdout.write('1. Testing MongoDB service availability...')
        try:
            client = pymongo.MongoClient('localhost', 27017, serverSelectionTimeoutMS=2000)
            client.admin.command('ping')
            self.stdout.write(self.style.SUCCESS('✅ MongoDB service is running'))
            
            # List all databases
            db_list = client.list_database_names()
            self.stdout.write(f'📊 Available databases: {db_list}')
            
            # Check if our database exists
            if 'smart_expense_manager' in db_list:
                self.stdout.write(self.style.SUCCESS('✅ smart_expense_manager database exists'))
                # Check collections in our database
                db = client['smart_expense_manager']
                collections = db.list_collection_names()
                self.stdout.write(f'📋 Collections: {collections}')
                
                # Check user_profile collection
                if 'user_profile' in collections:
                    user_count = db.user_profile.count_documents({})
                    self.stdout.write(f'👥 Users in user_profile collection: {user_count}')
                    
                    # Show sample users
                    users = list(db.user_profile.find({}, {'username': 1, 'email': 1}).limit(5))
                    if users:
                        self.stdout.write('Sample users:')
                        for user in users:
                            self.stdout.write(f'   - {user.get("username", "N/A")} ({user.get("email", "N/A")})')
                else:
                    self.stdout.write(self.style.WARNING('⚠️ user_profile collection not found'))
            else:
                self.stdout.write(self.style.WARNING('⚠️ smart_expense_manager database not found'))
            
            client.close()
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ MongoDB service not running: {e}'))
            self.stdout.write('Please start MongoDB service:')
            self.stdout.write('   - Windows: net start MongoDB')
            self.stdout.write('   - Or install MongoDB from: https://www.mongodb.com/try/download/community')
            return
        
        # Test 2: Test MongoEngine connection
        self.stdout.write('\n2. Testing MongoEngine connection...')
        try:
            # Disconnect and reconnect
            mongoengine.disconnect()
            
            # Connect with explicit parameters
            mongoengine.connect(
                db='smart_expense_manager',
                host='localhost',
                port=27017,
                alias='default',
                connect=True,
                serverSelectionTimeoutMS=5000
            )
            
            connection = get_connection()
            connection.admin.command('ping')
            self.stdout.write(self.style.SUCCESS('✅ MongoEngine connection successful'))
            
            # Test our models
            from apps.accounts.models import UserProfile
            
            # Count users using MongoEngine
            user_count = UserProfile.objects.count()
            self.stdout.write(f'👥 Users via MongoEngine: {user_count}')
            
            # Create a test user to verify persistence
            test_username = 'debug_test_user'
            existing_user = UserProfile.objects(username=test_username).first()
            
            if existing_user:
                self.stdout.write(f'🔍 Test user {test_username} already exists')
                # Verify password
                if existing_user.check_password('debug123'):
                    self.stdout.write(self.style.SUCCESS('✅ Password verification works'))
                else:
                    self.stdout.write(self.style.ERROR('❌ Password verification failed'))
            else:
                # Create new test user
                test_user = UserProfile(
                    username=test_username,
                    email='debug@test.com',
                    first_name='Debug',
                    last_name='User',
                    is_active=True
                )
                test_user.set_password('debug123')
                test_user.save()
                self.stdout.write(self.style.SUCCESS(f'✅ Created test user: {test_username}'))
                
                # Verify it was saved
                saved_user = UserProfile.objects(username=test_username).first()
                if saved_user:
                    self.stdout.write(self.style.SUCCESS('✅ User persistence verified'))
                    # Clean up
                    saved_user.delete()
                    self.stdout.write('🗑️ Cleaned up test user')
                else:
                    self.stdout.write(self.style.ERROR('❌ User was not persisted'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ MongoEngine connection failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')
        
        # Test 3: Check actual database after operations
        self.stdout.write('\n3. Final database verification...')
        try:
            client = pymongo.MongoClient('localhost', 27017, serverSelectionTimeoutMS=2000)
            db_list = client.list_database_names()
            self.stdout.write(f'📊 Final database list: {db_list}')
            
            if 'smart_expense_manager' in db_list:
                db = client['smart_expense_manager']
                collections = db.list_collection_names()
                self.stdout.write(f'📋 Final collections: {collections}')
                
                if 'user_profile' in collections:
                    user_count = db.user_profile.count_documents({})
                    self.stdout.write(f'👥 Final user count: {user_count}')
            
            client.close()
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Final verification failed: {e}'))
        
        self.stdout.write('\n🔍 Debugging complete!')