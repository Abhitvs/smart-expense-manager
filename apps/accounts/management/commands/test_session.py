"""
Test session handling to reproduce the MetaDict error
"""

from django.core.management.base import BaseCommand
from django.test import RequestFactory
from django.contrib.auth import authenticate, login
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.auth.middleware import AuthenticationMiddleware
from django.contrib.messages.middleware import MessageMiddleware


class Command(BaseCommand):
    help = 'Test session handling to reproduce MetaDict error'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Testing session handling...')
        
        try:
            # Create a request factory
            factory = RequestFactory()
            request = factory.post('/accounts/login/', {
                'username': 'testuser',
                'password': 'testpass123'
            })
            
            # Add session middleware
            session_middleware = SessionMiddleware(lambda req: None)
            session_middleware.process_request(request)
            request.session.save()
            
            # Add auth middleware
            auth_middleware = AuthenticationMiddleware(lambda req: None)
            auth_middleware.process_request(request)
            
            self.stdout.write('✅ Request created with session and auth middleware')
            
            # Test authentication
            self.stdout.write('\n🔐 Testing authenticate()...')
            user = authenticate(request, username='testuser', password='testpass123')
            
            if user:
                self.stdout.write(f'✅ User authenticated: {user.username}')
                self.stdout.write(f'🔍 User type: {type(user)}')
                self.stdout.write(f'🔍 User pk: {user.pk}')
                
                # Test login (this is where session serialization happens)
                self.stdout.write('\n🔐 Testing login()...')
                try:
                    login(request, user)
                    self.stdout.write('✅ Login successful')
                    self.stdout.write(f'🔍 Session user id: {request.session.get("_auth_user_id")}')
                except Exception as login_error:
                    self.stdout.write(self.style.ERROR(f'❌ Login failed: {login_error}'))
                    import traceback
                    self.stdout.write(f'   Traceback: {traceback.format_exc()}')
                
            else:
                self.stdout.write(self.style.ERROR('❌ Authentication failed'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Test failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')