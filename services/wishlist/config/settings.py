import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from shared.config import database_config, env_bool
from shared.django_utils import build_simplejwt_settings, common_installed_apps, common_middleware, common_rest_framework, common_templates

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-key-change-me")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = ["*"]
APPEND_SLASH = False

INSTALLED_APPS = common_installed_apps("wishlists")

MIDDLEWARE = common_middleware()

TEMPLATES = common_templates()

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {"default": database_config()}

# Wishlist service validates JWT but has no local User model
AUTHENTICATION_BACKENDS: list[str] = []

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
