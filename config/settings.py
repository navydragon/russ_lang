"""
Django settings for russ_lang project.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

from .database import database_settings

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Создаем директорию для логов, если её нет
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

# Явный путь: gunicorn/systemd могут иметь другой cwd, чем manage.py
_database_overrides = {
    key: value for key, value in os.environ.items()
    if key.startswith(('DB_', 'COURSE_SYNC_DB_'))
}
load_dotenv(BASE_DIR / '.env', override=True)
_database_env = {
    key: value for key, value in os.environ.items()
    if key.startswith(('DB_', 'COURSE_SYNC_DB_'))
}
_database_env.update(_database_overrides)

PORTAL_ROSTER_URL = os.getenv('PORTAL_ROSTER_URL', 'https://api.emiit.ru/_wt')
PORTAL_ROSTER_TOKEN = os.getenv('PORTAL_ROSTER_TOKEN', '')
PORTAL_ROSTER_TIMEOUT = float(os.getenv('PORTAL_ROSTER_TIMEOUT', '10'))
WEBSOFT_ASSIGNMENT_TOKEN = os.getenv('WEBSOFT_ASSIGNMENT_TOKEN', '')
WEBSOFT_ASSIGNMENT_ORIGIN = os.getenv('WEBSOFT_ASSIGNMENT_ORIGIN', '').rstrip('/')
# Origins, которым разрешено встраивать страницы заданий в iframe (плеер WebSoft).
ASSIGNMENT_FRAME_ANCESTORS = (
    os.getenv('ASSIGNMENT_FRAME_ANCESTORS', '').strip()
    or "'self' https://course.emiit.ru"
)

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-change-this-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
SESSION_COOKIE_SECURE = bool(WEBSOFT_ASSIGNMENT_TOKEN) and not DEBUG
# Задание открывается в iframe на course.emiit.ru, поэтому cookie сессии
# должна отправляться в стороннем контексте. SameSite=None требует Secure.
SESSION_COOKIE_SAMESITE = 'None' if SESSION_COOKIE_SECURE else 'Lax'

def _csv_env(name: str, default: str) -> list[str]:
    raw = os.getenv(name, default)
    if raw.strip() == '*':
        return ['*']
    return [item.strip() for item in raw.split(',') if item.strip()]


ALLOWED_HOSTS = _csv_env('ALLOWED_HOSTS', 'localhost,127.0.0.1')
CSRF_TRUSTED_ORIGINS = _csv_env('CSRF_TRUSTED_ORIGINS', '')


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'forwarder',
    'users',
    'students',
    'courses',
    'api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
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
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases

DATABASES = {'default': database_settings(BASE_DIR, _database_env)}


# Password validation
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = []


# Internationalization
# https://docs.djangoproject.com/en/5.0/topics/i18n/

LANGUAGE_CODE = 'ru-ru'

TIME_ZONE = 'Europe/Moscow'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.0/howto/static-files/

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Media (картинки уроков tasks и загружаемые файлы)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# CORS: только для /api/ — внешние сайты могут вызывать API
CORS_ALLOW_ALL_ORIGINS = os.getenv('CORS_ALLOW_ALL_ORIGINS', 'true').lower() == 'true'
CORS_URLS_REGEX = r'^/api/.*$'

# LLM (Pydantic AI, ProxyAPI — https://proxyapi.ru/docs/overview)
LLM_BASE_URL = os.getenv('LLM_BASE_URL', 'https://api.proxyapi.ru/openai/v1')
LLM_API_KEY = os.getenv('LLM_API_KEY', '')
LLM_MODEL = os.getenv('LLM_MODEL', 'gpt-4o-mini')
ROOM_DESCRIPTION_LLM_MODEL = os.getenv('ROOM_DESCRIPTION_LLM_MODEL', 'gpt-4.1')

# Nexara ASR (https://docs.nexara.ru/) — base ends with /v1 or /api/v1
NEXARA_BASE_URL = os.getenv('NEXARA_BASE_URL', 'https://api.nexara.ru/v1').rstrip('/')
NEXARA_API_KEY = os.getenv('NEXARA_API_KEY', '')
NEXARA_MODEL = os.getenv('NEXARA_MODEL', 'whisper-1')

# Default primary key field type
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Кастомная модель пользователя
AUTH_USER_MODEL = 'users.User'

# Настройки авторизации
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/my-groups/'
LOGOUT_REDIRECT_URL = '/login/'

# Email настройки
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.mail.ru')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 465))
EMAIL_USE_SSL = os.getenv('EMAIL_USE_SSL', 'True').lower() == 'true'
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'False').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'admin@emiit.ru')

# Настройки для восстановления пароля
PASSWORD_RESET_TIMEOUT = 86400  # 24 часа в секундах

# Logging configuration
def _log_handlers():
    handlers = []
    if os.getenv('LOG_TO_CONSOLE', 'true').lower() == 'true':
        handlers.append('console')
    if os.getenv('LOG_TO_FILE', 'true').lower() == 'true':
        handlers.append('file')
    return handlers or ['console']


LOG_HANDLERS = _log_handlers()
LOG_FILE = BASE_DIR / os.getenv('LOG_FILE', 'logs/django.log')

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': LOG_FILE,
            'formatter': 'verbose',
            'encoding': 'utf-8',
        },
    },
    'root': {
        'handlers': LOG_HANDLERS,
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': LOG_HANDLERS,
            'level': os.getenv('DJANGO_LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
        'forwarder': {
            'handlers': LOG_HANDLERS,
            'level': os.getenv('FORWARDER_LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
        'api': {
            'handlers': LOG_HANDLERS,
            'level': os.getenv('API_LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
        'courses': {
            'handlers': LOG_HANDLERS,
            'level': os.getenv('COURSES_LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
    },
}

