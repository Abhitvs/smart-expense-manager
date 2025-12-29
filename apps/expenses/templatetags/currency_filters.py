"""
Template filters for currency formatting
"""
from django import template
from decimal import Decimal
from utils.helpers import format_currency

register = template.Library()

@register.filter
def currency(value, symbol='₹'):
    """Format amount as Indian currency with proper commas and symbol"""
    if value is None:
        return f"{symbol}0.00"
    
    try:
        # Convert to Decimal for precise formatting
        if isinstance(value, str):
            value = Decimal(value)
        elif isinstance(value, (int, float)):
            value = Decimal(str(value))
        
        return format_currency(value, symbol)
    except (ValueError, TypeError):
        return f"{symbol}0.00"

@register.filter
def rupees(value):
    """Format amount specifically as Indian Rupees"""
    return currency(value, '₹')

@register.filter
def amount_words(value):
    """Convert amount to Indian number format words (lakhs, crores)"""
    if value is None:
        return "Zero"
    
    try:
        amount = float(value)
        
        if amount >= 10000000:  # 1 crore
            crore = amount / 10000000
            return f"{crore:.1f} crore{'s' if crore != 1 else ''}"
        elif amount >= 100000:  # 1 lakh
            lakh = amount / 100000
            return f"{lakh:.1f} lakh{'s' if lakh != 1 else ''}"
        elif amount >= 1000:  # 1 thousand
            thousand = amount / 1000
            return f"{thousand:.1f} thousand"
        else:
            return f"{amount:.0f}"
    except (ValueError, TypeError):
        return "Zero"

@register.filter
def format_indian_number(value):
    """Format number in Indian style with proper comma placement"""
    if value is None:
        return "0"
    
    try:
        # Convert to float for formatting
        num = float(value)
        
        # Format with Indian comma style
        if num >= 1000:
            # Convert to string and add commas in Indian style
            return f"{num:,.0f}".replace(',', '_').replace('_', ',')
        else:
            return f"{num:.0f}"
    except (ValueError, TypeError):
        return "0"