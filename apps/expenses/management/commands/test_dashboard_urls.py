"""
Management command to test all dashboard URLs for ObjectId validation errors
"""

from django.core.management.base import BaseCommand
from django.test import Client
from django.contrib.auth import login
from apps.accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Test all dashboard URLs to check for validation errors'

    def handle(self, *args, **options):
        # Get a test user
        user = UserProfile.objects(username='testuser').first()
        if not user:
            self.stdout.write(
                self.style.ERROR('Test user not found. Please create a user first.')
            )
            return

        # Create a test client
        client = Client()
        
        # Login the user
        self.stdout.write('🔐 Logging in as testuser...')
        response = client.post('/accounts/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        if response.status_code not in [200, 302]:
            self.stdout.write(
                self.style.ERROR(f'❌ Login failed with status {response.status_code}')
            )
            return
        
        self.stdout.write(
            self.style.SUCCESS('✅ Login successful')
        )
        
        # Test URLs that were problematic
        test_urls = [
            ('/dashboard/', 'Dashboard'),
            ('/dashboard/list/', 'Expense List'),
            ('/dashboard/add/', 'Add Expense'),
            ('/dashboard/categories/', 'Category List'),
            ('/dashboard/categories/add/', 'Add Category'),
            ('/dashboard/budgets/', 'Budget List'),
            ('/dashboard/budgets/add/', 'Add Budget'),
        ]
        
        self.stdout.write('\n🔧 Testing dashboard URLs...\n')
        
        success_count = 0
        total_count = len(test_urls)
        
        for url, name in test_urls:
            try:
                response = client.get(url)
                if response.status_code == 200:
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ {name}: {url} - OK')
                    )
                    success_count += 1
                elif response.status_code == 302:
                    self.stdout.write(
                        self.style.WARNING(f'🔄 {name}: {url} - Redirect')
                    )
                    success_count += 1
                else:
                    self.stdout.write(
                        self.style.ERROR(f'❌ {name}: {url} - Status {response.status_code}')
                    )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'❌ {name}: {url} - Error: {str(e)}')
                )
        
        self.stdout.write(f'\n📊 Results: {success_count}/{total_count} URLs working')
        
        if success_count == total_count:
            self.stdout.write(
                self.style.SUCCESS('🎉 All dashboard URLs are working correctly!')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'⚠️ {total_count - success_count} URLs need attention')
            )