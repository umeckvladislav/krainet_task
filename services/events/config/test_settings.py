"""SQLite settings for local pytest without Docker."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from shared.config import env_bool
from shared.django_utils import (
    build_simplejwt_settings,
    common_installed_apps,
    common_middleware,
    common_rest_framework,
    common_templates,
)

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "test-secret-key")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = ["*"]
APPEND_SLASH = False

INSTALLED_APPS = common_installed_apps("events_app")

MIDDLEWARE = common_middleware()

TEMPLATES = common_templates()

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    **common_rest_framework("shared.jwt_auth.JWTUserAuthentication"),
    "UNAUTHENTICATED_USER": None,
}
SIMPLE_JWT = build_simplejwt_settings()
