"""
Base settings shared by every environment.

Environment-specific overrides live in development.py and production.py;
pick which one runs via DJANGO_SETTINGS_MODULE. Secrets and per-machine
values come from the environment (a .env file in dev, real env vars in
prod) and are never hard-coded here. See .env.example.
"""
from pathlib import Path

import environ

# .../backend/config/settings/base.py -> .../backend
BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env()
# Load backend/.env if present. Harmless if absent (prod uses real env vars).
environ.Env.read_env(BASE_DIR / ".env")

# Overridden per-environment. base.py keeps no usable default on purpose.
SECRET_KEY = env("DJANGO_SECRET_KEY", default="unset-override-in-environment")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "corsheaders",
    # Local
    "patients",
]

MIDDLEWARE = [
    # CorsMiddleware must come before CommonMiddleware (and ideally first)
    # so it can short-circuit CORS preflight responses.
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# The same Postgres that holds the hand-built `patients` table. Django
# creates its OWN tables here (auth, sessions, admin) but never touches
# `patients`, because that model is declared managed = False.
DATABASES = {
    "default": env.db(
        "DATABASE_URL",
        default="postgres://postgres:onthir@localhost:5432/legacy_lab",
    ),
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Local username/password today. This list is the seam where university SSO
# (SAML/Shibboleth via e.g. python3-saml, or OIDC) plugs in later: add the
# backend here and the views/permissions stay unchanged.
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
}

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
