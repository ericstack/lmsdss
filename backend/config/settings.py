"""Django settings for the LMSDSS migration project."""
from datetime import timedelta
from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-insecure-key")
DEBUG = os.getenv("DEBUG", "False") == "True"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # third party
    "rest_framework",
    "corsheaders",
    "django_filters",
    # local
    "apps.members",
    "apps.catalog",
    "apps.circulation",
    "apps.engagement",
    "apps.dss",
]

MIDDLEWARE = [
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
WSGI_APPLICATION = "config.wsgi.application"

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

DB_ENGINE = os.getenv("DB_ENGINE", "django.db.backends.mysql")
if "sqlite" in DB_ENGINE:
    DATABASES = {
        "default": {"ENGINE": DB_ENGINE, "NAME": BASE_DIR / "dev.sqlite3"}
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": DB_ENGINE,
            "NAME": os.getenv("DB_NAME", "db_lms"),
            "USER": os.getenv("DB_USER", "root"),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "3306"),
            "OPTIONS": {"charset": "utf8mb4"},
        }
    }

# Optional read-only connection to the legacy PHP MySQL database, used only by
# the `etl_legacy` management command. Set LEGACY_DB_NAME in .env to enable.
if os.getenv("LEGACY_DB_NAME"):
    DATABASES["legacy"] = {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("LEGACY_DB_NAME"),
        "USER": os.getenv("LEGACY_DB_USER", "root"),
        "PASSWORD": os.getenv("LEGACY_DB_PASSWORD", ""),
        "HOST": os.getenv("LEGACY_DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("LEGACY_DB_PORT", "3306"),
        "OPTIONS": {"charset": "utf8mb4"},
        "TIME_ZONE": "Asia/Manila",
    }

AUTH_USER_MODEL = "members.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

# Legacy MD5 hashes supported for upgrade-on-login, then re-hashed to argon2/pbkdf2.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "apps.members.hashers.LegacyUnsaltedMD5Hasher",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "config.pagination.StandardPagination",
    "PAGE_SIZE": 25,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
}

CORS_ALLOWED_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

# SMS gateway (legacy used iTexMo). "console" logs instead of sending — the safe
# default for dev. Set SMS_BACKEND=http + SMS_API_URL/SMS_API_KEY for real sends.
SMS_BACKEND = os.getenv("SMS_BACKEND", "console")
SMS_API_URL = os.getenv("SMS_API_URL", "https://www.itexmo.com/php_api/api.php")
SMS_API_KEY = os.getenv("SMS_API_KEY", "")

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Manila"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
