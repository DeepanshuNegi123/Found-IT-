"""
Django settings for foundit project.
Campus Lost and Found Platform with Ownership Verification and Custody Chain.
Track P: Django + PostgreSQL (Neon).

HOW TO CONFIGURE YOUR DATABASE:
  1. Copy .env.example to .env
  2. Paste your Neon connection string into DATABASE_URL in .env
  3. Run:  python manage.py migrate
  4. Run:  python manage.py seed_data   (optional demo data)
"""

from pathlib import Path
import os
from urllib.parse import urlparse

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# .env loader  (no extra packages needed – pure stdlib)
# ---------------------------------------------------------------------------
def _load_env(env_file=BASE_DIR / '.env'):
    """
    Reads KEY=VALUE lines from a .env file and sets them as environment
    variables.  Lines starting with # are ignored.  Quotes are stripped.
    """
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, _, value = line.partition('=')
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


_load_env()


# ---------------------------------------------------------------------------
# Core security settings
# ---------------------------------------------------------------------------
SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-ju8ozdpjod=ofqd!0=#40hs3ur%^%6teka=#x*89%v_ac#bn-c'
)

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = [h.strip() for h in os.environ.get('ALLOWED_HOSTS', '*').split(',') if h.strip()]

_csrf_env = os.environ.get('CSRF_TRUSTED_ORIGINS', '')
CSRF_TRUSTED_ORIGINS = [o.strip() for o in _csrf_env.split(',') if o.strip()] or [
    'http://127.0.0.1:8000',
    'http://localhost:8000',
    'https://*.up.railway.app',
    'https://*.fly.dev',
    'https://*.pythonanywhere.com',
    'https://*.ngrok-free.app',
]
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')


# ---------------------------------------------------------------------------
# Application definition
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # FoundIt core business apps
    'accounts',
    'items',
    'custody',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'foundit.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
            ],
        },
    },
]

WSGI_APPLICATION = 'foundit.wsgi.application'


# ---------------------------------------------------------------------------
# Database – PostgreSQL via Neon (psycopg v3)
# ---------------------------------------------------------------------------
# Set DATABASE_URL in your .env file.  Example Neon URL format:
#   postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require
#
# If DATABASE_URL is not set, falls back to local SQLite so the project still
# starts even before you have a Neon account.
# ---------------------------------------------------------------------------
_DATABASE_URL = os.environ.get('DATABASE_URL', '')

if _DATABASE_URL:
    _parsed = urlparse(_DATABASE_URL)

    # Build OPTIONS dict – Neon requires SSL
    _OPTIONS = {}
    if 'sslmode' in _DATABASE_URL:
        _OPTIONS['sslmode'] = 'require'

    DATABASES = {
        'default': {
            # psycopg v3 uses the standard django.db.backends.postgresql engine
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': _parsed.path.lstrip('/'),
            'USER': _parsed.username,
            'PASSWORD': _parsed.password,
            'HOST': _parsed.hostname,
            'PORT': _parsed.port or 5432,
            'OPTIONS': _OPTIONS,
        }
    }
else:
    # Fallback: SQLite (useful for local hacking when you don't have Neon yet)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


# ---------------------------------------------------------------------------
# Custom User Model (must be set before first migration)
# ---------------------------------------------------------------------------
AUTH_USER_MODEL = 'accounts.CustomUser'


# ---------------------------------------------------------------------------
# Password validation
# ---------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 6},
    },
]


# ---------------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Static & media files
# ---------------------------------------------------------------------------
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static'] if (BASE_DIR / 'static').exists() else []
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
    },
}

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ---------------------------------------------------------------------------
# Auth redirects
# ---------------------------------------------------------------------------
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'board'
LOGOUT_REDIRECT_URL = 'board'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
