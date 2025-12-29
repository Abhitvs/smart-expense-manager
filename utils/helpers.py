"""
Utility helper functions for the Smart Expense Manager.
"""
import os
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List, Dict, Any
import re

def generate_unique_filename(original_filename: str) -> str:
    """Generate a unique filename while preserving the extension."""
    name, ext = os.path.splitext(original_filename)
    unique_id = uuid.uuid4().hex[:8]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{name}_{timestamp}_{unique_id}{ext}"

def validate_file_extension(filename: str, allowed_extensions: List[str]) -> bool:
    """Validate if file extension is allowed."""
    if not filename:
        return False
    ext = filename.lower().split('.')[-1]
    return ext in [e.lower() for e in allowed_extensions]

def format_currency(amount: Decimal, currency_symbol: str = "₹") -> str:
    """Format currency amount in Indian format."""
    if amount is None:
        return f"{currency_symbol}0.00"
    
    # Convert to float for formatting
    amount_float = float(amount)
    
    # Indian number format with commas
    if amount_float >= 10000000:  # 1 crore
        crore = amount_float / 10000000
        return f"{currency_symbol}{crore:,.2f} Cr"
    elif amount_float >= 100000:  # 1 lakh
        lakh = amount_float / 100000
        return f"{currency_symbol}{lakh:,.2f} L"
    else:
        return f"{currency_symbol}{amount_float:,.2f}"

def parse_currency_input(currency_str: str) -> Optional[Decimal]:
    """Parse currency input string to Decimal."""
    if not currency_str:
        return None
    
    # Remove currency symbols and whitespace
    cleaned = re.sub(r'[₹$,\s]', '', currency_str)
    
    try:
        return Decimal(cleaned)
    except (ValueError, TypeError):
        return None

def get_date_range(period: str) -> tuple:
    """Get start and end dates for a given period."""
    today = datetime.now().date()
    
    if period == 'today':
        return today, today
    elif period == 'week':
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
        return start, end
    elif period == 'month':
        start = today.replace(day=1)
        if today.month == 12:
            end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
        return start, end
    elif period == 'year':
        start = today.replace(month=1, day=1)
        end = today.replace(month=12, day=31)
        return start, end
    else:
        return today, today

def calculate_split_amounts(total_amount: Decimal, split_type: str, participants: List[Dict]) -> List[Dict]:
    """Calculate split amounts based on split type."""
    if split_type == 'equal':
        amount_per_person = total_amount / Decimal(len(participants))
        for participant in participants:
            participant['amount_owed'] = amount_per_person
    elif split_type == 'custom':
        # Amounts should already be set in participants
        pass
    elif split_type == 'percentage':
        for participant in participants:
            percentage = Decimal(participant.get('percentage', 0))
            participant['amount_owed'] = (total_amount * percentage) / Decimal(100)
    
    return participants

def clean_phone_number(phone: str) -> str:
    """Clean and format phone number."""
    if not phone:
        return ""
    
    # Remove all non-digit characters
    cleaned = re.sub(r'\D', '', phone)
    
    # Add country code if not present
    if len(cleaned) == 10:
        cleaned = f"91{cleaned}"
    
    return cleaned

def validate_indian_phone(phone: str) -> bool:
    """Validate Indian phone number format."""
    cleaned = clean_phone_number(phone)
    
    # Should be 12 digits starting with 91 followed by valid mobile prefix
    if len(cleaned) != 12 or not cleaned.startswith('91'):
        return False
    
    # Valid Indian mobile prefixes
    valid_prefixes = ['916', '917', '918', '919']
    return any(cleaned.startswith(prefix) for prefix in valid_prefixes)

def get_financial_year_dates(year: Optional[int] = None) -> tuple:
    """Get financial year start and end dates (April 1 to March 31)."""
    if year is None:
        current_date = datetime.now().date()
        if current_date.month >= 4:
            year = current_date.year
        else:
            year = current_date.year - 1
    
    start_date = datetime(year, 4, 1).date()
    end_date = datetime(year + 1, 3, 31).date()
    
    return start_date, end_date

def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text with ellipsis if it exceeds max length."""
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."

def get_category_color(category_name: str) -> str:
    """Get color for expense category."""
    colors = {
        'food': '#FF6B6B',
        'transportation': '#4ECDC4',
        'shopping': '#45B7D1',
        'groceries': '#96CEB4',
        'healthcare': '#FECA57',
        'entertainment': '#FF9FF3',
        'education': '#54A0FF',
        'utilities': '#FD79A8',
        'rent': '#FDCB6E',
        'personal': '#6C5CE7',
        'travel': '#A29BFE',
        'clothing': '#E17055',
        'electronics': '#00B894',
        'investments': '#00CEC9',
        'miscellaneous': '#B2BEC3'
    }
    
    # Return color based on category name (case insensitive)
    for key, color in colors.items():
        if key in category_name.lower():
            return color
    
    # Default color
    return '#74B9FF'

def calculate_percentage_change(current: Decimal, previous: Decimal) -> float:
    """Calculate percentage change between two values."""
    if previous == 0:
        return 100.0 if current > 0 else 0.0
    
    change = ((current - previous) / previous) * 100
    return round(float(change), 2)

def get_month_name(month_number: int) -> str:
    """Get month name from month number."""
    months = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    
    if 1 <= month_number <= 12:
        return months[month_number - 1]
    return 'Unknown'

def paginate_queryset(queryset, page_number: int, per_page: int = 20):
    """Paginate a queryset manually."""
    total_count = len(queryset)
    start = (page_number - 1) * per_page
    end = start + per_page
    
    return {
        'items': queryset[start:end],
        'total_count': total_count,
        'page_number': page_number,
        'per_page': per_page,
        'total_pages': (total_count + per_page - 1) // per_page,
        'has_next': end < total_count,
        'has_previous': page_number > 1,
    }