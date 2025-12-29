"""
Custom validators for the Smart Expense Manager.
"""
import re
from decimal import Decimal
from datetime import datetime, date
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from typing import Any

def validate_positive_amount(value: Decimal) -> None:
    """Validate that amount is positive."""
    if value is None:
        raise ValidationError("Amount cannot be empty.")
    
    if value <= 0:
        raise ValidationError("Amount must be greater than zero.")

def validate_phone_number(value: str) -> None:
    """Validate Indian phone number format."""
    if not value:
        return
    
    # Remove all non-digit characters
    cleaned = re.sub(r'\D', '', value)
    
    # Check if it's a valid Indian mobile number
    if len(cleaned) == 10:
        if not cleaned.startswith(('6', '7', '8', '9')):
            raise ValidationError("Invalid Indian mobile number format.")
    elif len(cleaned) == 12:
        if not cleaned.startswith('91') or not cleaned[2:].startswith(('6', '7', '8', '9')):
            raise ValidationError("Invalid Indian mobile number format.")
    else:
        raise ValidationError("Phone number must be 10 digits or 12 digits with country code.")

def validate_expense_date(value: date) -> None:
    """Validate expense date is not in future."""
    if value > date.today():
        raise ValidationError("Expense date cannot be in the future.")
    
    # Don't allow dates older than 10 years
    ten_years_ago = date.today().replace(year=date.today().year - 10)
    if value < ten_years_ago:
        raise ValidationError("Expense date cannot be older than 10 years.")

def validate_file_size(value) -> None:
    """Validate file size is within limits."""
    if value.size > 10 * 1024 * 1024:  # 10MB
        raise ValidationError("File size cannot exceed 10MB.")

def validate_image_file(value) -> None:
    """Validate uploaded file is an image."""
    if not value:
        return
    
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif']
    allowed_content_types = ['image/jpeg', 'image/png', 'image/gif']
    
    # Check file extension
    import os
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in allowed_extensions:
        raise ValidationError(f"Only {', '.join(allowed_extensions)} files are allowed.")
    
    # Check content type
    if hasattr(value, 'content_type') and value.content_type not in allowed_content_types:
        raise ValidationError("Invalid file type.")

def validate_receipt_file(value) -> None:
    """Validate uploaded receipt file."""
    if not value:
        return
    
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.pdf']
    allowed_content_types = ['image/jpeg', 'image/png', 'application/pdf']
    
    # Check file extension
    import os
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in allowed_extensions:
        raise ValidationError(f"Only {', '.join(allowed_extensions)} files are allowed for receipts.")
    
    # Check content type
    if hasattr(value, 'content_type') and value.content_type not in allowed_content_types:
        raise ValidationError("Invalid receipt file type.")
    
    # Validate file size
    validate_file_size(value)

def validate_percentage(value: float) -> None:
    """Validate percentage is between 0 and 100."""
    if value is None:
        return
    
    if not (0 <= value <= 100):
        raise ValidationError("Percentage must be between 0 and 100.")

def validate_split_amounts(participants: list, total_amount: Decimal) -> None:
    """Validate split amounts add up to total amount."""
    if not participants:
        raise ValidationError("At least one participant is required.")
    
    total_split = sum(Decimal(str(p.get('amount_owed', 0))) for p in participants)
    
    # Allow small rounding differences (up to 1 paisa)
    if abs(total_split - total_amount) > Decimal('0.01'):
        raise ValidationError(f"Split amounts (₹{total_split}) don't match total amount (₹{total_amount}).")

def validate_budget_amount(value: Decimal) -> None:
    """Validate budget amount."""
    validate_positive_amount(value)
    
    # Maximum budget limit
    if value > Decimal('10000000'):  # 1 crore
        raise ValidationError("Budget amount cannot exceed ₹1,00,00,000.")

def validate_username(value: str) -> None:
    """Validate username format."""
    if not value:
        raise ValidationError("Username is required.")
    
    if len(value) < 3:
        raise ValidationError("Username must be at least 3 characters long.")
    
    if len(value) > 30:
        raise ValidationError("Username cannot exceed 30 characters.")
    
    # Allow only alphanumeric characters, underscores, and hyphens
    if not re.match(r'^[a-zA-Z0-9_-]+$', value):
        raise ValidationError("Username can only contain letters, numbers, underscores, and hyphens.")

def validate_description_length(value: str) -> None:
    """Validate description length."""
    if value and len(value) > 500:
        raise ValidationError("Description cannot exceed 500 characters.")

def validate_tag(value: str) -> None:
    """Validate individual tag format."""
    if not value:
        return
    
    if len(value) > 30:
        raise ValidationError("Tag cannot exceed 30 characters.")
    
    if not re.match(r'^[a-zA-Z0-9_-]+$', value):
        raise ValidationError("Tag can only contain letters, numbers, underscores, and hyphens.")

def validate_tags_list(value: list) -> None:
    """Validate list of tags."""
    if not value:
        return
    
    if len(value) > 10:
        raise ValidationError("Cannot have more than 10 tags.")
    
    # Check for duplicates
    if len(value) != len(set(value)):
        raise ValidationError("Duplicate tags are not allowed.")
    
    # Validate each tag
    for tag in value:
        validate_tag(tag)

# Regex validators
indian_phone_validator = RegexValidator(
    regex=r'^(\+91|91)?[6-9]\d{9}$',
    message="Enter a valid Indian phone number.",
    code='invalid_phone'
)

username_validator = RegexValidator(
    regex=r'^[a-zA-Z0-9_-]+$',
    message="Username can only contain letters, numbers, underscores, and hyphens.",
    code='invalid_username'
)

amount_validator = RegexValidator(
    regex=r'^\d+(\.\d{1,2})?$',
    message="Enter a valid amount (up to 2 decimal places).",
    code='invalid_amount'
)