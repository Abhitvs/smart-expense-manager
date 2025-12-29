"""
Views for accounts app.
"""

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import TemplateView, FormView
from django.http import JsonResponse
from apps.accounts.models import UserProfile


class LoginView(BaseLoginView):
    template_name = 'accounts/login.html'
    success_url = reverse_lazy('expenses:dashboard')
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return self.success_url
    
    def form_valid(self, form):
        messages.success(self.request, f"Welcome back, {form.get_user().first_name or form.get_user().username}!")
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password. Please try again.")
        return super().form_invalid(form)


class LogoutView(BaseLogoutView):
    template_name = 'accounts/logout.html'
    next_page = reverse_lazy('accounts:login')
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.success(request, "You have been successfully logged out.")
        return super().dispatch(request, *args, **kwargs)


class RegisterView(TemplateView):
    template_name = 'accounts/register.html'
    
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('expenses:dashboard')
        return super().get(request, *args, **kwargs)
    
    def post(self, request, *args, **kwargs):
        # Get form data
        email = request.POST.get('email')
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        # Basic validation
        if not all([email, username, password1, password2, first_name, last_name]):
            messages.error(request, "All fields are required.")
            return self.get(request, *args, **kwargs)
        
        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return self.get(request, *args, **kwargs)
        
        if len(password1) < 8:
            messages.error(request, "Password must be at least 8 characters long.")
            return self.get(request, *args, **kwargs)
        
        try:
            # Try MongoDB first
            from apps.accounts.models import UserProfile
            
            # Check if user already exists
            if UserProfile.objects(email=email).first():
                messages.error(request, "An account with this email already exists.")
                return self.get(request, *args, **kwargs)
            
            if UserProfile.objects(username=username).first():
                messages.error(request, "This username is already taken.")
                return self.get(request, *args, **kwargs)
            
            # Create new user
            user = UserProfile(
                email=email,
                username=username,
                first_name=first_name,
                last_name=last_name,
                is_active=True
            )
            user.set_password(password1)
            user.save()
            
            # Create default categories for the new user
            from django.core.management import call_command
            try:
                call_command('create_default_categories', user=email)
            except Exception as e:
                print(f"Error creating default categories: {e}")
            
            messages.success(request, "Account created successfully! You can now sign in.")
            return redirect('accounts:login')
            
        except Exception as e:
            # Fallback to temporary storage for development
            print(f"MongoDB not available, using temporary storage: {e}")
            
            try:
                from apps.accounts.temp_models import get_temp_user, create_temp_user
                
                # Check if user already exists in temp storage
                if get_temp_user(email) or get_temp_user(username):
                    messages.error(request, "An account with this email or username already exists.")
                    return self.get(request, *args, **kwargs)
                
                # Create temporary user
                create_temp_user(username, email, password1, first_name, last_name)
                
                messages.success(request, "Account created successfully! You can now sign in. (Note: Using temporary storage - data will not persist)")
                return redirect('accounts:login')
                
            except Exception as temp_error:
                messages.error(request, "An error occurred while creating your account. Please try again.")
                print(f"Temp storage error: {temp_error}")
                return self.get(request, *args, **kwargs)


class ProfileView(TemplateView):
    template_name = 'accounts/profile.html'


class ProfileEditView(TemplateView):
    template_name = 'accounts/profile_edit.html'


class PasswordChangeView(TemplateView):
    template_name = 'accounts/password_change.html'


class PasswordResetView(TemplateView):
    template_name = 'accounts/password_reset.html'


class PasswordResetConfirmView(TemplateView):
    template_name = 'accounts/password_reset_confirm.html'


class EmailVerificationView(TemplateView):
    template_name = 'accounts/email_verification.html'


class ResendVerificationView(TemplateView):
    template_name = 'accounts/resend_verification.html'


class ContactListView(TemplateView):
    template_name = 'accounts/contact_list.html'


class ContactCreateView(TemplateView):
    template_name = 'accounts/contact_create.html'


class ContactEditView(TemplateView):
    template_name = 'accounts/contact_edit.html'


class ContactDeleteView(TemplateView):
    template_name = 'accounts/contact_delete.html'