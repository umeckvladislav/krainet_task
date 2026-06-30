import uuid
from datetime import datetime, timedelta, timezone


def get_tokens_for_user(user) -> dict:
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    refresh["role"] = getattr(user, "role", "USER")
    access = refresh.access_token
    access["role"] = getattr(user, "role", "USER")
    return {
        "access": str(access),
        "refresh": str(refresh),
    }


def blacklist_refresh_token(raw_token: str) -> None:
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
    from rest_framework_simplejwt.tokens import RefreshToken

    try:
        token = RefreshToken(raw_token)
        outstanding = OutstandingToken.objects.get(jti=token["jti"])
        BlacklistedToken.objects.get_or_create(token=outstanding)
    except OutstandingToken.DoesNotExist:
        pass


def build_simplejwt_settings() -> dict:
    from shared.config import jwt_settings

    cfg = jwt_settings()
    return {
        "ACCESS_TOKEN_LIFETIME": timedelta(minutes=cfg["ACCESS_TOKEN_LIFETIME_MINUTES"]),
        "REFRESH_TOKEN_LIFETIME": timedelta(days=cfg["REFRESH_TOKEN_LIFETIME_DAYS"]),
        "ROTATE_REFRESH_TOKENS": True,
        "BLACKLIST_AFTER_ROTATION": True,
        "UPDATE_LAST_LOGIN": True,
        "ALGORITHM": cfg["ALGORITHM"],
        "SIGNING_KEY": cfg["SIGNING_KEY"],
        "AUTH_HEADER_TYPES": ("Bearer",),
        "USER_ID_FIELD": "id",
        "USER_ID_CLAIM": "user_id",
    }


def default_auto_field() -> str:
    return "django.db.models.BigAutoField"


def common_installed_apps(service_app: str) -> list[str]:
    return [
        "django.contrib.admin",
        "django.contrib.auth",
        "django.contrib.contenttypes",
        "django.contrib.sessions",
        "django.contrib.messages",
        "django.contrib.staticfiles",
        "rest_framework",
        "rest_framework_simplejwt",
        "rest_framework_simplejwt.token_blacklist",
        service_app,
    ]


def common_middleware() -> list[str]:
    return [
        "django.middleware.security.SecurityMiddleware",
        "django.middleware.common.CommonMiddleware",
        "django.middleware.csrf.CsrfViewMiddleware",
        "django.contrib.sessions.middleware.SessionMiddleware",
        "django.contrib.auth.middleware.AuthenticationMiddleware",
        "django.contrib.messages.middleware.MessageMiddleware",
        "django.middleware.clickjacking.XFrameOptionsMiddleware",
    ]


def common_templates() -> list[dict]:
    return [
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


def common_rest_framework(auth_class: str) -> dict:
    return {
        "DEFAULT_AUTHENTICATION_CLASSES": (auth_class,),
        "DEFAULT_PERMISSION_CLASSES": (
            "rest_framework.permissions.IsAuthenticated",
        ),
        "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
        "PAGE_SIZE": 20,
        "DATETIME_FORMAT": "%Y-%m-%dT%H:%M:%SZ",
        "DATETIME_INPUT_FORMATS": ["%Y-%m-%dT%H:%M:%SZ", "iso-8601"],
    }


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
