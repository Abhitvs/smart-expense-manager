"""
Clear all sessions to reset authentication state
"""

from django.core.management.base import BaseCommand
from django.contrib.sessions.models import Session


class Command(BaseCommand):
    help = 'Clear all Django sessions'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Clearing all sessions...')
        
        try:
            # Clear all sessions
            session_count = Session.objects.all().count()
            Session.objects.all().delete()
            
            self.stdout.write(self.style.SUCCESS(f'✅ Cleared {session_count} sessions'))
            self.stdout.write('🔄 All users will need to log in again')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error clearing sessions: {e}'))