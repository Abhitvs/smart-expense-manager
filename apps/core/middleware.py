"""
MongoDB Connection Middleware for Smart Expense Manager
Ensures MongoDB connection is maintained throughout request lifecycle
and handles session key parsing for MongoDB ObjectId
"""

import mongoengine
from mongoengine.connection import get_connection
from django.http import HttpResponse
from django.conf import settings
from django.contrib.auth import get_backends
from django.contrib.auth.models import AnonymousUser


class MongoDBConnectionMiddleware:
    """
    Middleware to ensure MongoDB connection is available for each request
    and handle session key parsing for MongoDB ObjectId
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Ensure MongoDB connection before processing request
        self.ensure_connection()
        
        response = self.get_response(request)
        
        return response
    
    def ensure_connection(self):
        """Ensure MongoDB connection is active"""
        try:
            # Try to ping the database
            connection = get_connection()
            connection.admin.command('ping')
        except Exception as e:
            print(f"⚠️ MongoDB connection lost, reconnecting: {e}")
            try:
                # Reconnect using the setup function
                from config.settings.base import setup_mongodb
                setup_mongodb()
                print("✅ MongoDB reconnected successfully")
            except Exception as reconnect_error:
                print(f"❌ Failed to reconnect MongoDB: {reconnect_error}")
                # Don't fail the request, let the application handle the connection error
    
    def process_exception(self, request, exception):
        """Handle MongoDB connection exceptions"""
        if "ConnectionFailure" in str(type(exception)) or "ServerSelectionTimeoutError" in str(type(exception)):
            print(f"🔥 MongoDB connection exception during request: {exception}")
            # Try to reconnect for the next request
            try:
                from config.settings.base import setup_mongodb
                setup_mongodb()
            except Exception:
                pass
        return None


class MongoDBAuthMiddleware:
    """
    Custom authentication middleware that handles MongoDB ObjectId session keys
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Custom user loading logic
        request.user = self.get_user(request)
        
        response = self.get_response(request)
        
        return response
    
    def get_user(self, request):
        """Get user from session with MongoDB ObjectId support"""
        from django.contrib.auth import SESSION_KEY, BACKEND_SESSION_KEY
        
        try:
            user_id = request.session[SESSION_KEY]
            backend_path = request.session[BACKEND_SESSION_KEY]
        except KeyError:
            return AnonymousUser()
        
        # Get the authentication backend
        for backend in get_backends():
            if backend.__class__.__module__ + '.' + backend.__class__.__name__ == backend_path:
                try:
                    # Use our custom backend that handles string IDs
                    user = backend.get_user(user_id)
                    if user:
                        return user
                except Exception as e:
                    print(f"❌ Error getting user from backend {backend_path}: {e}")
                    pass
        
        return AnonymousUser()