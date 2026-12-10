"""Production-style Docker/PostgreSQL/Redis settings for FinTechX."""
import os

from .base import *  # noqa: F403, F401
from .base import REDIS_URL, parse_database_url

DEBUG = False

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgres://fintechx:fintechx_secret@postgres:5432/fintechx_db",
)
DATABASES = {"default": parse_database_url(DATABASE_URL)}

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_URL,
    }
}

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
CELERY_TASK_ALWAYS_EAGER = False
