"""
Test session key handling for MongoDB ObjectId
"""

from django.core.management.base import BaseCommand
from django.test import RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.auth.middleware import AuthenticationMiddleware
from django.contrib.auth import authenticate, login, get_user
from django.contrib.auth.models import AnonymousUser


class Command(BaseCommand):
    help = 'Test session key validation issue'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Testing session key validation...')
        
        try:
            # Create a request with session
            factory = RequestFactory()
            request = factory.get('/dashboard/')
            
            # Add session middleware
            session_middleware = SessionMiddleware(lambda req: None)
            session_middleware.process_request(request)
            request.session.save()
            
            # Add auth middleware
            auth_middleware = AuthenticationMiddleware(lambda req: None)
            auth_middleware.process_request(request)
            
            # Authenticate user
            user = authenticate(request, username='testuser', password='testpass123')
            if user:
                self.stdout.write(f'✅ User authenticated: {user.username}')
                
                # Test login (this should work now)
                login(request, user)
                self.stdout.write('✅ Login successful')
                
                # Test session key storage
                session_key = request.session.get('_auth_user_id')
                self.stdout.write(f'🔍 Session key: {session_key} (type: {type(session_key)})')
                
                # Test getting user from session (this is where the error occurs)
                self.stdout.write('\n🔐 Testing get_user from session...')
                
                # Simulate what Django does internally
                try:
                    retrieved_user = get_user(request)
                    if retrieved_user:
                        self.stdout.write(f'✅ User retrieved from session: {retrieved_user.username}')
                        self.stdout.write(f'🔍 Retrieved user type: {type(retrieved_user)}')
                    else:
                        self.stdout.write('❌ No user retrieved from session')
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'❌ Error retrieving user from session: {e}'))
                    import traceback
                    self.stdout.write(f'   Traceback: {traceback.format_exc()}')
                
            else:
                self.stdout.write(self.style.ERROR('❌ Authentication failed'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Test failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')