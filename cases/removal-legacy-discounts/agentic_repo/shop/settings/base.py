DEBUG = False
TIME_ZONE = "UTC"
USE_TZ = True
ENABLED_FLAGS = {"new_search", "fast_checkout"}

CACHES = {
    "default": {"BACKEND": "django.core.cache.backends.redis.RedisCache"},
}

FEATURE_FLAGS_BACKEND = "shop.flags.DatabaseBackend"

PAGINATION_DEFAULT = 20
