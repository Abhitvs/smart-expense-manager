"""
Custom exceptions for the Smart Expense Manager application.
"""

class SmartExpenseManagerException(Exception):
    """Base exception class for Smart Expense Manager."""
    pass

class ValidationError(SmartExpenseManagerException):
    """Raised when validation fails."""
    pass

class AuthenticationError(SmartExpenseManagerException):
    """Raised when authentication fails."""
    pass

class AuthorizationError(SmartExpenseManagerException):
    """Raised when user is not authorized to perform an action."""
    pass

class OCRProcessingError(SmartExpenseManagerException):
    """Raised when OCR processing fails."""
    pass

class OpenAIAPIError(SmartExpenseManagerException):
    """Raised when OpenAI API request fails."""
    pass

class FileUploadError(SmartExpenseManagerException):
    """Raised when file upload fails."""
    pass

class SplitCalculationError(SmartExpenseManagerException):
    """Raised when split calculation fails."""
    pass

class BudgetExceededError(SmartExpenseManagerException):
    """Raised when budget is exceeded."""
    pass

class PaymentProcessingError(SmartExpenseManagerException):
    """Raised when payment processing fails."""
    pass

class DatabaseConnectionError(SmartExpenseManagerException):
    """Raised when database connection fails."""
    pass

class ExportError(SmartExpenseManagerException):
    """Raised when data export fails."""
    pass

class ImportError(SmartExpenseManagerException):
    """Raised when data import fails."""
    pass

class NotificationError(SmartExpenseManagerException):
    """Raised when sending notifications fails."""
    pass

class CacheError(SmartExpenseManagerException):
    """Raised when cache operations fail."""
    pass