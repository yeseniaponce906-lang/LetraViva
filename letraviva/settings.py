"""
Django settings for Libreria Letra Viva.
Configuracion local y produccion.
"""

import os

from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


# ==========================================
# DIRECTORIO PRINCIPAL
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ==========================================
# VARIABLES DE ENTORNO
# ==========================================

EN_RENDER = os.environ.get('RENDER') == 'true'

DEBUG = not EN_RENDER


# ==========================================
# SEGURIDAD
# ==========================================

SECRET_KEY = os.environ.get('SECRET_KEY')

if not SECRET_KEY:

    if EN_RENDER:
        raise ImproperlyConfigured(
            'Debes configurar SECRET_KEY en Render.'
        )

    SECRET_KEY = 'clave-local-solo-para-desarrollo-letraviva'


ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
]

CSRF_TRUSTED_ORIGINS = []

RENDER_EXTERNAL_HOSTNAME = os.environ.get(
    'RENDER_EXTERNAL_HOSTNAME'
)

if RENDER_EXTERNAL_HOSTNAME:

    ALLOWED_HOSTS.append(
        RENDER_EXTERNAL_HOSTNAME
    )

    CSRF_TRUSTED_ORIGINS.append(
        f'https://{RENDER_EXTERNAL_HOSTNAME}'
    )


# ==========================================
# APLICACIONES
# ==========================================

INSTALLED_APPS = [

    'django.contrib.admin',

    'django.contrib.auth',

    'django.contrib.contenttypes',

    'django.contrib.sessions',

    'django.contrib.messages',

    'django.contrib.staticfiles',

    'tienda.apps.TiendaConfig',

]


# ==========================================
# MIDDLEWARE
# ==========================================

MIDDLEWARE = [

    'django.middleware.security.SecurityMiddleware',

    'django.contrib.sessions.middleware.SessionMiddleware',

    'django.middleware.common.CommonMiddleware',

    'django.middleware.csrf.CsrfViewMiddleware',

    'django.contrib.auth.middleware.AuthenticationMiddleware',

    'django.contrib.messages.middleware.MessageMiddleware',

    'django.middleware.clickjacking.XFrameOptionsMiddleware',

]


# ==========================================
# CONFIGURACION DE URLS
# ==========================================

ROOT_URLCONF = 'letraviva.urls'


# ==========================================
# PLANTILLAS HTML
# ==========================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [],

        'APP_DIRS': True,

        'OPTIONS': {

            'context_processors': [

                'django.template.context_processors.request',

                'django.contrib.auth.context_processors.auth',

                'django.contrib.messages.context_processors.messages',

                'tienda.context_processors.categorias_globales',

                'tienda.context_processors.carrito_global',

                'tienda.context_processors.favoritos_globales',

            ],

        },

    },
]


WSGI_APPLICATION = 'letraviva.wsgi.application'


# ==========================================
# BASE DE DATOS LOCAL - SQLITE
# ==========================================

DATABASES = {

    'default': {

        'ENGINE': 'django.db.backends.sqlite3',

        'NAME': BASE_DIR / 'db.sqlite3',

    }

}


# ==========================================
# BASE DE DATOS EN RENDER - POSTGRESQL
# ==========================================

if EN_RENDER:

    import dj_database_url

    DATABASE_URL = os.environ.get('DATABASE_URL')

    if not DATABASE_URL:

        raise ImproperlyConfigured(
            'Debes configurar DATABASE_URL en Render.'
        )

    DATABASES['default'] = dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=600,
    )


# ==========================================
# VALIDACION DE CONTRASENAS
# ==========================================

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


# ==========================================
# IDIOMA Y ZONA HORARIA
# ==========================================

LANGUAGE_CODE = 'es-mx'

TIME_ZONE = 'America/Mexico_City'

USE_I18N = True

USE_TZ = True


# ==========================================
# ARCHIVOS ESTATICOS
# CSS, JAVASCRIPT, LOGOTIPO Y BANNER
# ==========================================

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'


# ==========================================
# ARCHIVOS MULTIMEDIA
# ==========================================

MEDIA_URL = '/media/'

MEDIA_ROOT = BASE_DIR / 'media'


# ==========================================
# ALMACENAMIENTO LOCAL
# ==========================================

STORAGES = {

    'default': {

        'BACKEND': 'django.core.files.storage.FileSystemStorage',

    },

    'staticfiles': {

        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',

    },

}


# ==========================================
# CONFIGURACION DE PRODUCCION
# ==========================================

if EN_RENDER:

    # WhiteNoise

    MIDDLEWARE.insert(
        1,
        'whitenoise.middleware.WhiteNoiseMiddleware'
    )

    STORAGES['staticfiles'] = {

        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',

    }

    # Cloudinary

    INSTALLED_APPS += [

        'cloudinary_storage',

        'cloudinary',

    ]

    CLOUDINARY_URL = os.environ.get('CLOUDINARY_URL')

    if not CLOUDINARY_URL:

        raise ImproperlyConfigured(
            'Debes configurar CLOUDINARY_URL en Render.'
        )

    STORAGES['default'] = {

        'BACKEND': 'cloudinary_storage.storage.MediaCloudinaryStorage',

    }

    # Seguridad HTTPS

    SECURE_PROXY_SSL_HEADER = (
        'HTTP_X_FORWARDED_PROTO',
        'https'
    )

    SECURE_SSL_REDIRECT = True

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True


# ==========================================
# CLAVE PRIMARIA
# ==========================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ==========================================
# CONFIGURACION DE AUTENTICACION
# ==========================================

LOGIN_URL = 'tienda:login'

LOGIN_REDIRECT_URL = 'tienda:perfil'

LOGOUT_REDIRECT_URL = 'tienda:inicio'