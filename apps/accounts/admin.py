"""Admin configuration for accounts app.

Note: MongoEngine models don't work with Django's admin interface out of the box.
This file contains admin configurations that would work if using Django ORM models.
For MongoEngine models, consider using a custom admin interface or third-party solutions.
"""

from django.contrib import admin

# MongoEngine models can't be directly registered with Django admin
# Consider using django-mongoengine-admin or building a custom admin interface

# Example admin configurations (commented out as they don't work with MongoEngine):

# from apps.accounts.models import UserProfile, Contact

# @admin.register(UserProfile)
# class UserProfileAdmin(admin.ModelAdmin):
#     list_display = ['username', 'email', 'is_active', 'created_at']
#     list_filter = ['is_active', 'is_verified', 'created_at']
#     search_fields = ['username', 'email', 'first_name', 'last_name']

# Customize admin site
admin.site.site_header = "Smart Expense Manager Admin"
admin.site.site_title = "SEM Admin Portal"
admin.site.index_title = "Welcome to Smart Expense Manager Administration"