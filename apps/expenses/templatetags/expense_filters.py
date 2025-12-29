"""
Custom template filters for expense management
"""
import base64
from django import template
from django.forms.widgets import Widget

register = template.Library()

@register.filter
def base64_encode(value):
    """Convert bytes or file content to base64 string"""
    if value is None:
        return ''
    
    try:
        if hasattr(value, 'read'):
            # It's a file-like object (GridFS file)
            content = value.read()
            value.seek(0)  # Reset file pointer
            return base64.b64encode(content).decode('utf-8')
        elif isinstance(value, bytes):
            return base64.b64encode(value).decode('utf-8')
        elif isinstance(value, str):
            return base64.b64encode(value.encode('utf-8')).decode('utf-8')
        else:
            return ''
    except Exception:
        return ''

@register.filter
def to_base64(value):
    """Alias for base64_encode for backward compatibility"""
    return base64_encode(value)

@register.filter(name='add_class')
def add_class(field, css_class):
    """Add CSS classes to form fields"""
    if hasattr(field, 'as_widget'):
        return field.as_widget(attrs={"class": css_class})
    return field