"""
Django base settings for smart_expense_manager project.
"""

import os
from pathlib import Path
from decouple import config
from dotenv import load_dotenv


load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-me-in-production')

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'corsheaders',
    'crispy_forms',
    'crispy_bootstrap5',
    'django_extensions',
]

LOCAL_APPS = [
    'apps.accounts',
    'apps.expenses',
    'apps.ai_engine',
    'apps.splitting',
    'apps.analytics',
    'apps.core',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'apps.core.middleware.MongoDBAuthMiddleware',  # Custom auth middleware for MongoDB
    'apps.core.middleware.MongoDBConnectionMiddleware',  # Ensure MongoDB connection
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database
# Django requires a database configuration even when using MongoDB
# This SQLite database is used for Django's built-in features like sessions, admin, etc.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# MongoDB Configuration using MongoEngine
import mongoengine

# MongoDB settings
MONGODB_SETTINGS = {
    'db': config('MONGODB_DB', default='smart_expense_manager'),
    'host': config('MONGODB_HOST', default='localhost'),
    'port': config('MONGODB_PORT', default=27017, cast=int),
    'username': config('MONGODB_USERNAME', default=''),
    'password': config('MONGODB_PASSWORD', default=''),
    'authentication_source': config('MONGODB_AUTH_SOURCE', default='admin'),
    'connect': True,  # Connect immediately and maintain connection
    'maxPoolSize': 100,
    'minPoolSize': 10,
    'maxIdleTimeMS': 30000,
    'waitQueueTimeoutMS': 10000,
    'serverSelectionTimeoutMS': 10000,
    'connectTimeoutMS': 10000,
    'socketTimeoutMS': 0,  # No timeout for socket operations
    'retryWrites': True,
}

# Initialize MongoDB connection
def setup_mongodb():
    """Initialize MongoDB connection with fallback to mock DB"""
    try:
        # Disconnect any existing connections
        mongoengine.disconnect()
        
        # Build connection parameters from MONGODB_SETTINGS
        connection_params = dict(MONGODB_SETTINGS)
        connection_params['alias'] = 'default'  # Explicitly set as default connection
        
        # Add authentication if provided
        if MONGODB_SETTINGS['username'] and MONGODB_SETTINGS['password']:
            connection_params['username'] = MONGODB_SETTINGS['username']
            connection_params['password'] = MONGODB_SETTINGS['password']
            connection_params['authentication_source'] = MONGODB_SETTINGS['authentication_source']
        
        # Connect to MongoDB with all settings
        mongoengine.connect(**connection_params)
        
        # Test the connection
        from mongoengine.connection import get_connection
        connection = get_connection(alias='default')
        connection.admin.command('ping')
        
        # Verify default connection is available
        default_conn = mongoengine.connection.get_connection()
        default_conn.admin.command('ping')
        
        print(f"✅ MongoDB connected successfully: {MONGODB_SETTINGS['db']} at {MONGODB_SETTINGS['host']}:{MONGODB_SETTINGS['port']}")
        print(f"✅ Default connection established and verified")
        print(f"✅ Connection pool: min={MONGODB_SETTINGS['minPoolSize']}, max={MONGODB_SETTINGS['maxPoolSize']}")
        return True
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        print(f"⚠️ MongoDB not available. Using mock database for development.")
        print("   To use real MongoDB:")
        print("   1. Install MongoDB: https://www.mongodb.com/try/download/community")
        print("   2. Or use MongoDB Atlas: https://www.mongodb.com/atlas")
        print("   3. Update MONGODB_HOST and MONGODB_PORT in your .env file")
        
        # Setup mock MongoDB for development
        try:
            from apps.core.mock_mongodb import setup_mock_mongodb
            setup_mock_mongodb()
            return False  # Indicates using mock DB
        except Exception as mock_error:
            print(f"❌ Mock database setup failed: {mock_error}")
            return False

# Call setup_mongodb when settings are loaded
MONGODB_CONNECTED = setup_mongodb()

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentication
AUTHENTICATION_BACKENDS = [
    'apps.accounts.backends.MongoEngineBackend',
    'django.contrib.auth.backends.ModelBackend',  # Fallback
]

LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/accounts/login/'

# Django Rest Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

# Crispy Forms
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# File Upload Settings
MAX_UPLOAD_SIZE = config('MAX_UPLOAD_SIZE', default=10485760, cast=int)  # 10MB
FILE_UPLOAD_MAX_MEMORY_SIZE = MAX_UPLOAD_SIZE

# Allowed file extensions for receipt upload
ALLOWED_RECEIPT_EXTENSIONS = ['jpg', 'jpeg', 'png', 'pdf']

# OpenAI Configuration
OPENAI_API_KEY = config('Your OPENAI_API_KEY', default='')

# OCR Configuration
TESSERACT_CMD_PATH = config('TESSERACT_CMD_PATH', default='tesseract')

# Email Configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')

# Celery Configuration
CELERY_BROKER_URL = config('REDIS_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('REDIS_URL', default='redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
        'apps': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG',
            'propagate': True,
        },
    },
}