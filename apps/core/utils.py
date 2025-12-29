"""
Core utilities and helper functions.
"""

from functools import wraps
from datetime import datetime, timedelta
from django.http import JsonResponse
from django.core.cache import cache
from apps.core.models import UserActivity


def log_user_activity(activity_type, description):
    """Decorator to log user activities."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Execute the view
            response = view_func(request, *args, **kwargs)
            
            # Log activity if user is authenticated
            if hasattr(request, 'user') and hasattr(request.user, 'id'):
                try:
                    UserActivity.log_activity(
                        user=request.user,
                        activity_type=activity_type,
                        description=description,
                        ip_address=get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', ''),
                        device_type=get_device_type(request),
                    )
                except Exception as e:
                    # Don't break the view if logging fails
                    print(f"Failed to log activity: {e}")
            
            return response
        return wrapper
    return decorator


def get_client_ip(request):
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_device_type(request):
    """Detect device type from user agent."""
    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
    
    if 'mobile' in user_agent or 'android' in user_agent or 'iphone' in user_agent:
        return 'mobile'
    elif 'tablet' in user_agent or 'ipad' in user_agent:
        return 'tablet'
    else:
        return 'desktop'


def cache_response(timeout=300, key_prefix=''):
    """Cache response decorator."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Generate cache key
            cache_key = f"{key_prefix}:{request.path}:{request.GET.urlencode()}"
            if hasattr(request, 'user') and hasattr(request.user, 'id'):
                cache_key += f":{request.user.id}"
            
            # Try to get from cache
            cached_response = cache.get(cache_key)
            if cached_response:
                return cached_response
            
            # Execute view and cache response
            response = view_func(request, *args, **kwargs)
            cache.set(cache_key, response, timeout)
            
            return response
        return wrapper
    return decorator


def rate_limit(requests_per_minute=60):
    """Rate limiting decorator."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Generate rate limit key
            ip = get_client_ip(request)
            key = f"rate_limit:{view_func.__name__}:{ip}"
            
            # Check current count
            current_count = cache.get(key, 0)
            if current_count >= requests_per_minute:
                return JsonResponse({
                    'error': 'Rate limit exceeded. Please try again later.'
                }, status=429)
            
            # Increment counter
            cache.set(key, current_count + 1, 60)  # Reset every minute
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_ajax():
    """Decorator to require AJAX requests."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'error': 'This endpoint only accepts AJAX requests.'
                }, status=400)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def json_response(success=True, message='', data=None, status=200):
    """Helper function to create consistent JSON responses."""
    response_data = {
        'success': success,
        'message': message,
    }
    
    if data is not None:
        response_data['data'] = data
    
    return JsonResponse(response_data, status=status)


def handle_api_errors(view_func):
    """Decorator to handle common API errors."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            return view_func(request, *args, **kwargs)
        except ValueError as e:
            return json_response(
                success=False,
                message=f"Invalid input: {str(e)}",
                status=400
            )
        except PermissionError as e:
            return json_response(
                success=False,
                message="Permission denied",
                status=403
            )
        except Exception as e:
            # Log the error
            print(f"API Error in {view_func.__name__}: {e}")
            return json_response(
                success=False,
                message="An unexpected error occurred",
                status=500
            )
    return wrapper


def format_datetime(dt, format_type='datetime'):
    """Format datetime for display."""
    if not dt:
        return ''
    
    if format_type == 'date':
        return dt.strftime('%d/%m/%Y')
    elif format_type == 'time':
        return dt.strftime('%H:%M')
    elif format_type == 'datetime':
        return dt.strftime('%d/%m/%Y %H:%M')
    elif format_type == 'relative':
        now = datetime.now()
        diff = now - dt
        
        if diff.days == 0:
            if diff.seconds < 3600:  # Less than 1 hour
                minutes = diff.seconds // 60
                return f"{minutes} minutes ago" if minutes > 1 else "1 minute ago"
            else:  # Less than 1 day
                hours = diff.seconds // 3600
                return f"{hours} hours ago" if hours > 1 else "1 hour ago"
        elif diff.days == 1:
            return "Yesterday"
        elif diff.days < 7:
            return f"{diff.days} days ago"
        else:
            return dt.strftime('%d/%m/%Y')
    
    return str(dt)


def get_financial_year_range(year=None):
    """Get financial year date range (April 1 to March 31)."""
    if year is None:
        current_date = datetime.now().date()
        if current_date.month >= 4:
            year = current_date.year
        else:
            year = current_date.year - 1
    
    start_date = datetime(year, 4, 1).date()
    end_date = datetime(year + 1, 3, 31).date()
    
    return start_date, end_date


def calculate_percentage(part, total):
    """Calculate percentage safely."""
    if total == 0:
        return 0
    return round((part / total) * 100, 2)


def clean_and_validate_amount(amount_str):
    """Clean and validate amount string."""
    if not amount_str:
        return None
    
    # Remove currency symbols and spaces
    import re
    cleaned = re.sub(r'[₹$,\s]', '', str(amount_str))
    
    try:
        from decimal import Decimal
        return Decimal(cleaned)
    except:
        raise ValueError("Invalid amount format")


def generate_unique_slug(base_slug, model_class, field_name='slug'):
    """Generate unique slug for models."""
    import re
    from datetime import datetime
    
    # Clean the base slug
    base_slug = re.sub(r'[^\w\s-]', '', base_slug.lower())
    base_slug = re.sub(r'[-\s]+', '-', base_slug)
    
    # Check if base slug is unique
    if not model_class.objects(**{field_name: base_slug}).first():
        return base_slug
    
    # Generate unique slug by appending timestamp
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    return f"{base_slug}-{timestamp}"


def send_notification_email(user, subject, template, context=None):
    """Send notification email to user."""
    try:
        from django.core.mail import send_mail
        from django.template.loader import render_to_string
        from django.conf import settings
        
        if not user.preferences.email_notifications:
            return False
        
        context = context or {}
        context['user'] = user
        
        html_message = render_to_string(template, context)
        
        send_mail(
            subject=subject,
            message='',  # Text message (empty for HTML only)
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False
        )
        
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False