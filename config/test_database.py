from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from .database import POSTGRESQL, SQLITE, database_settings


class DatabaseSettingsTests(SimpleTestCase):
    base_dir = Path(__file__).parent

    def test_sqlite_default_and_explicit_choice(self):
        expected = {'ENGINE': SQLITE, 'NAME': self.base_dir / 'db.sqlite3'}
        self.assertEqual(database_settings(self.base_dir, {}), expected)
        self.assertEqual(database_settings(self.base_dir, {
            'DB_ENGINE': 'sqlite', 'DB_NAME': 'postgres_db',
        }), expected)

    def test_postgresql_reads_environment(self):
        env = {
            'DB_ENGINE': 'postgres',
            'DB_NAME': 'example_db',
            'DB_USER': 'example_user',
            'DB_PASSWORD': 'example_password',
            'DB_HOST': '127.0.0.1',
            'DB_PORT': '15432',
            'DB_CONNECT_TIMEOUT': '6',
            'DB_SSLMODE': 'require',
        }
        self.assertEqual(database_settings(self.base_dir, env), {
            'ENGINE': POSTGRESQL,
            'NAME': 'example_db',
            'USER': 'example_user',
            'PASSWORD': 'example_password',
            'HOST': '127.0.0.1',
            'PORT': '15432',
            'OPTIONS': {'connect_timeout': 6, 'sslmode': 'require'},
        })

    def test_invalid_engine_or_incomplete_postgresql_configuration_fails(self):
        with self.assertRaisesMessage(ImproperlyConfigured, 'DB_ENGINE'):
            database_settings(self.base_dir, {'DB_ENGINE': 'unsupported'})
        with self.assertRaisesMessage(ImproperlyConfigured, 'DB_NAME, DB_USER'):
            database_settings(self.base_dir, {'DB_ENGINE': 'postgres'})
        with self.assertRaisesMessage(ImproperlyConfigured, 'DB_CONNECT_TIMEOUT'):
            database_settings(self.base_dir, {
                'DB_ENGINE': 'postgres', 'DB_NAME': 'example_db',
                'DB_USER': 'example_user', 'DB_CONNECT_TIMEOUT': 'invalid',
            })
