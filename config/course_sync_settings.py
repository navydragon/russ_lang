"""Профиль PostgreSQL для синхронизации курса с поддержкой SSH-туннеля."""
from django.core.exceptions import ImproperlyConfigured

from .database import POSTGRESQL
from .settings import *  # noqa: F403
from .settings import _database_env

_database = DATABASES['default']  # noqa: F405
if _database['ENGINE'] != POSTGRESQL:
    raise ImproperlyConfigured('Для синхронизации заполните DB_ENGINE=postgres в .env.')

DATABASES = {'default': {
    **_database,
    'HOST': _database_env.get('COURSE_SYNC_DB_HOST') or _database['HOST'],
    'PORT': _database_env.get('COURSE_SYNC_DB_PORT') or _database['PORT'],
}}
# Этот профиль не предоставляет страницу с подменой student_code.
DEBUG = False
