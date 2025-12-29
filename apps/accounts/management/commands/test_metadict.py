"""
Test authentication directly to reproduce the MetaDict error
"""

from django.core.management.base import BaseCommand
from apps.accounts.backends import MongoEngineBackend
from apps.accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Test authentication to reproduce MetaDict error'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Testing authentication to reproduce MetaDict error...')
        
        try:
            # Test direct model query
            self.stdout.write('\n1. Testing direct UserProfile query...')
            user = UserProfile.objects(username='testuser').first()
            if user:
                self.stdout.write(f'✅ Found user: {user.username}')
                self.stdout.write(f'🔍 User type: {type(user)}')
                self.stdout.write(f'🔍 User ID: {user.id} (type: {type(user.id)})')
                self.stdout.write(f'🔍 Has pk attribute: {hasattr(user, "pk")}')
                
                # Test creating DjangoUserWrapper directly
                self.stdout.write('\n2. Testing DjangoUserWrapper creation...')
                from apps.accounts.backends import DjangoUserWrapper
                try:
                    wrapped = DjangoUserWrapper(user)
                    self.stdout.write(f'✅ DjangoUserWrapper created successfully')
                    self.stdout.write(f'🔍 Wrapped user pk: {wrapped.pk}')
                    self.stdout.write(f'🔍 Wrapped user id: {wrapped.id}')
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'❌ Error creating DjangoUserWrapper: {e}'))
                    import traceback
                    self.stdout.write(f'   Traceback: {traceback.format_exc()}')
                
                # Test authentication backend
                self.stdout.write('\n3. Testing authentication backend...')
                backend = MongoEngineBackend()
                try:
                    auth_user = backend.authenticate(None, username='testuser', password='testpass123')
                    if auth_user:
                        self.stdout.write(f'✅ Authentication successful')
                        self.stdout.write(f'🔍 Auth user pk: {auth_user.pk}')
                        self.stdout.write(f'🔍 Auth user type: {type(auth_user)}')
                    else:
                        self.stdout.write(self.style.ERROR('❌ Authentication failed'))
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'❌ Authentication error: {e}'))
                    import traceback
                    self.stdout.write(f'   Traceback: {traceback.format_exc()}')
            else:
                self.stdout.write(self.style.ERROR('❌ User testuser not found'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Test failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')