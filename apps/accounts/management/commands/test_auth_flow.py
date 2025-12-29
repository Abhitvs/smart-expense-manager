"""
Test the complete authentication flow with new middleware
"""

from django.core.management.base import BaseCommand
from django.test import Client
from django.urls import reverse


class Command(BaseCommand):
    help = 'Test complete authentication flow'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Testing complete authentication flow...')
        
        # Create a test client
        client = Client()
        
        try:
            # Test 1: Access login page
            self.stdout.write('\n1. Testing login page access...')
            response = client.get('/accounts/login/')
            if response.status_code == 200:
                self.stdout.write(self.style.SUCCESS('✅ Login page accessible'))
            else:
                self.stdout.write(self.style.ERROR(f'❌ Login page failed: {response.status_code}'))
                return
            
            # Test 2: Login with test credentials
            self.stdout.write('\n2. Testing login submission...')
            login_data = {
                'username': 'testuser',
                'password': 'testpass123'
            }
            response = client.post('/accounts/login/', login_data, follow=True)
            
            if response.status_code == 200:
                self.stdout.write(self.style.SUCCESS('✅ Login submission successful'))
                
                # Check if we're redirected (successful login typically redirects)
                if len(response.redirect_chain) > 0:
                    self.stdout.write(f'🔄 Redirected to: {response.redirect_chain[-1][0]}')
                else:
                    self.stdout.write('⚠️ No redirect after login (might indicate login failed)')
            else:
                self.stdout.write(self.style.ERROR(f'❌ Login submission failed: {response.status_code}'))
                return
            
            # Test 3: Access dashboard (requires authentication)
            self.stdout.write('\n3. Testing dashboard access...')
            try:
                response = client.get('/dashboard/')
                if response.status_code == 200:
                    self.stdout.write(self.style.SUCCESS('✅ Dashboard accessible after login'))
                elif response.status_code == 302:
                    self.stdout.write('🔄 Dashboard redirected (might not be logged in)')
                else:
                    self.stdout.write(self.style.ERROR(f'❌ Dashboard access failed: {response.status_code}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ Dashboard access error: {e}'))
                import traceback
                self.stdout.write(f'   Traceback: {traceback.format_exc()}')
            
            # Test 4: Check session data
            self.stdout.write('\n4. Testing session data...')
            session = client.session
            if '_auth_user_id' in session:
                self.stdout.write(f'✅ User ID in session: {session["_auth_user_id"]}')
                self.stdout.write(f'🔍 Session key type: {type(session["_auth_user_id"])}')
            else:
                self.stdout.write('❌ No user ID found in session')
            
            if '_auth_user_backend' in session:
                self.stdout.write(f'✅ Auth backend: {session["_auth_user_backend"]}')
            else:
                self.stdout.write('❌ No auth backend found in session')
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Test failed: {e}'))
            import traceback
            self.stdout.write(f'   Traceback: {traceback.format_exc()}')