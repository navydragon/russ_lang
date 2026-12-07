from django.core.exceptions import ImproperlyConfigured


POSTGRESQL = 'django.db.backends.postgresql'
SQLITE = 'django.db.backends.sqlite3'


def database_settings(base_dir, env):
    engine = (env.get('DB_ENGINE') or '').strip().lower() or 'sqlite'
    if engine in ('sqlite', 'sqlite3', SQLITE):
        return {'ENGINE': SQLITE, 'NAME': base_dir / 'db.sqlite3'}
    if engine not in ('postgres', 'postgresql', POSTGRESQL):
        raise ImproperlyConfigured('DB_ENGINE должен быть postgres или sqlite.')

    missing = [key for key in ('DB_NAME', 'DB_USER') if not (env.get(key) or '').strip()]
    if missing:
        raise ImproperlyConfigured('Для PostgreSQL заполните ' + ', '.join(missing) + '.')
    try:
        timeout = int(env.get('DB_CONNECT_TIMEOUT') or '10')
        if timeout < 1:
            raise ValueError
    except ValueError:
        raise ImproperlyConfigured('DB_CONNECT_TIMEOUT должен быть целым числом больше нуля.') from None

    options = {'connect_timeout': timeout}
    if env.get('DB_SSLMODE'):
        options['sslmode'] = env['DB_SSLMODE']
    return {
        'ENGINE': POSTGRESQL,
        'NAME': env['DB_NAME'],
        'USER': env['DB_USER'],
        'PASSWORD': env.get('DB_PASSWORD', ''),
        'HOST': env.get('DB_HOST', 'localhost'),
        'PORT': env.get('DB_PORT') or '5432',
        'OPTIONS': options,
    }
