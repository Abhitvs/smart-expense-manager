"""
Constants for the Smart Expense Manager application.
"""

# Expense Categories with Icons and Colors
EXPENSE_CATEGORIES = [
    {
        'name': 'Food & Dining',
        'slug': 'food',
        'icon': '🍽️',
        'color': '#FF6B6B',
        'description': 'Restaurants, cafes, food delivery, dining out'
    },
    {
        'name': 'Transportation',
        'slug': 'transportation',
        'icon': '🚗',
        'color': '#4ECDC4',
        'description': 'Fuel, public transport, cab rides, vehicle maintenance'
    },
    {
        'name': 'Shopping & Retail',
        'slug': 'shopping',
        'icon': '🛍️',
        'color': '#45B7D1',
        'description': 'General shopping, retail purchases, online shopping'
    },
    {
        'name': 'Groceries',
        'slug': 'groceries',
        'icon': '🛒',
        'color': '#96CEB4',
        'description': 'Grocery shopping, vegetables, daily essentials'
    },
    {
        'name': 'Healthcare & Medical',
        'slug': 'healthcare',
        'icon': '🏥',
        'color': '#FECA57',
        'description': 'Doctor visits, medicines, medical tests, health insurance'
    },
    {
        'name': 'Entertainment',
        'slug': 'entertainment',
        'icon': '🎬',
        'color': '#FF9FF3',
        'description': 'Movies, games, streaming services, events, concerts'
    },
    {
        'name': 'Education & Books',
        'slug': 'education',
        'icon': '📚',
        'color': '#54A0FF',
        'description': 'Books, courses, school fees, educational materials'
    },
    {
        'name': 'Utilities & Bills',
        'slug': 'utilities',
        'icon': '💡',
        'color': '#FD79A8',
        'description': 'Electricity, water, gas, internet, phone bills'
    },
    {
        'name': 'Rent & Housing',
        'slug': 'rent',
        'icon': '🏠',
        'color': '#FDCB6E',
        'description': 'House rent, maintenance, property tax, home improvement'
    },
    {
        'name': 'Personal Care',
        'slug': 'personal',
        'icon': '💄',
        'color': '#6C5CE7',
        'description': 'Salon, spa, cosmetics, personal grooming'
    },
    {
        'name': 'Travel & Tourism',
        'slug': 'travel',
        'icon': '✈️',
        'color': '#A29BFE',
        'description': 'Flights, hotels, vacation, travel insurance'
    },
    {
        'name': 'Clothing & Fashion',
        'slug': 'clothing',
        'icon': '👔',
        'color': '#E17055',
        'description': 'Clothes, shoes, accessories, fashion items'
    },
    {
        'name': 'Electronics & Gadgets',
        'slug': 'electronics',
        'icon': '📱',
        'color': '#00B894',
        'description': 'Mobile, laptop, electronics, gadgets, tech accessories'
    },
    {
        'name': 'Investments & Savings',
        'slug': 'investments',
        'icon': '💰',
        'color': '#00CEC9',
        'description': 'Mutual funds, stocks, fixed deposits, insurance premiums'
    },
    {
        'name': 'Miscellaneous',
        'slug': 'miscellaneous',
        'icon': '📋',
        'color': '#B2BEC3',
        'description': 'Other expenses not covered in above categories'
    }
]

# Split Types
SPLIT_TYPES = [
    ('equal', 'Equal Split'),
    ('custom', 'Custom Amount'),
    ('percentage', 'Percentage Based'),
]

# Expense Status
EXPENSE_STATUS = [
    ('pending', 'Pending'),
    ('confirmed', 'Confirmed'),
    ('disputed', 'Disputed'),
]

# Split Status
SPLIT_STATUS = [
    ('pending', 'Pending'),
    ('accepted', 'Accepted'),
    ('declined', 'Declined'),
    ('settled', 'Settled'),
]

# Notification Types
NOTIFICATION_TYPES = [
    ('split_request', 'Split Request'),
    ('split_accepted', 'Split Accepted'),
    ('split_declined', 'Split Declined'),
    ('payment_received', 'Payment Received'),
    ('budget_alert', 'Budget Alert'),
    ('spending_insight', 'Spending Insight'),
    ('settlement_reminder', 'Settlement Reminder'),
    ('general', 'General'),
]

# AI Insight Types
AI_INSIGHT_TYPES = [
    ('spending_pattern', 'Spending Pattern'),
    ('budget_alert', 'Budget Alert'),
    ('saving_tip', 'Saving Tip'),
    ('anomaly', 'Spending Anomaly'),
    ('category_analysis', 'Category Analysis'),
    ('trend_analysis', 'Trend Analysis'),
]

# Priority Levels
PRIORITY_LEVELS = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
    ('urgent', 'Urgent'),
]

# Time Periods for Analytics
TIME_PERIODS = [
    ('today', 'Today'),
    ('yesterday', 'Yesterday'),
    ('this_week', 'This Week'),
    ('last_week', 'Last Week'),
    ('this_month', 'This Month'),
    ('last_month', 'Last Month'),
    ('this_quarter', 'This Quarter'),
    ('last_quarter', 'Last Quarter'),
    ('this_year', 'This Year'),
    ('last_year', 'Last Year'),
    ('custom', 'Custom Range'),
]

# Chart Types
CHART_TYPES = [
    ('pie', 'Pie Chart'),
    ('doughnut', 'Doughnut Chart'),
    ('bar', 'Bar Chart'),
    ('line', 'Line Chart'),
    ('area', 'Area Chart'),
    ('polar', 'Polar Area Chart'),
]

# Export Formats
EXPORT_FORMATS = [
    ('csv', 'CSV'),
    ('excel', 'Excel'),
    ('pdf', 'PDF'),
    ('json', 'JSON'),
]

# Currency Symbols
CURRENCY_SYMBOLS = {
    'INR': '₹',
    'USD': '$',
    'EUR': '€',
    'GBP': '£',
}

# Default Currency
DEFAULT_CURRENCY = 'INR'

# File Upload Settings
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'gif']
ALLOWED_RECEIPT_EXTENSIONS = ['jpg', 'jpeg', 'png', 'pdf']

# OCR Settings
OCR_CONFIDENCE_THRESHOLD = 0.7
OCR_TIMEOUT = 30  # seconds

# Gemini Settings
GEMINI_MODEL = 'gemini-1.5-flash'
GEMINI_MAX_TOKENS = 1000
GEMINI_TEMPERATURE = 0.3

# OpenAI Settings (deprecated - using Gemini now)
# OPENAI_MODEL = 'gpt-3.5-turbo'
# OPENAI_MAX_TOKENS = 1000
# OPENAI_TEMPERATURE = 0.3

# Budget Alert Thresholds
BUDGET_ALERT_THRESHOLDS = {
    'warning': 0.75,  # 75%
    'danger': 0.90,   # 90%
    'exceeded': 1.00, # 100%
}

# Pagination Settings
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Cache Timeouts (in seconds)
CACHE_TIMEOUTS = {
    'analytics': 300,      # 5 minutes
    'categories': 3600,    # 1 hour
    'user_profile': 1800,  # 30 minutes
    'dashboard': 180,      # 3 minutes
}

# Date Formats
DATE_FORMAT = '%d/%m/%Y'
DATETIME_FORMAT = '%d/%m/%Y %H:%M'
TIME_FORMAT = '%H:%M'

# Regular Expressions
PATTERNS = {
    'phone': r'^(\+91|91)?[6-9]\d{9}$',
    'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
    'amount': r'^\d+(\.\d{1,2})?$',
    'username': r'^[a-zA-Z0-9_-]+$',
}

# API Rate Limits
API_RATE_LIMITS = {
    'ocr': 60,      # 60 requests per minute
    'openai': 30,   # 30 requests per minute
    'general': 100, # 100 requests per minute
}

# Error Messages
ERROR_MESSAGES = {
    'invalid_amount': 'Please enter a valid amount.',
    'invalid_phone': 'Please enter a valid Indian phone number.',
    'invalid_email': 'Please enter a valid email address.',
    'file_too_large': 'File size cannot exceed 10MB.',
    'invalid_file_type': 'Invalid file type.',
    'required_field': 'This field is required.',
    'permission_denied': 'You do not have permission to perform this action.',
    'not_found': 'The requested resource was not found.',
    'server_error': 'An internal server error occurred.',
}

# Success Messages
SUCCESS_MESSAGES = {
    'expense_created': 'Expense created successfully!',
    'expense_updated': 'Expense updated successfully!',
    'expense_deleted': 'Expense deleted successfully!',
    'split_created': 'Expense split successfully!',
    'payment_recorded': 'Payment recorded successfully!',
    'profile_updated': 'Profile updated successfully!',
    'budget_set': 'Budget set successfully!',
}

# Email Templates
EMAIL_TEMPLATES = {
    'split_request': 'emails/split_request.html',
    'payment_reminder': 'emails/payment_reminder.html',
    'budget_alert': 'emails/budget_alert.html',
    'welcome': 'emails/welcome.html',
}

# Default User Preferences
DEFAULT_USER_PREFERENCES = {
    'currency': 'INR',
    'date_format': 'DD/MM/YYYY',
    'theme': 'light',
    'notifications': {
        'email': True,
        'push': True,
        'split_requests': True,
        'budget_alerts': True,
        'spending_insights': True,
    },
    'privacy': {
        'profile_visibility': 'friends',
        'expense_visibility': 'private',
    }
}