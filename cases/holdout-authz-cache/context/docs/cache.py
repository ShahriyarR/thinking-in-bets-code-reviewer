# Repository file outside the diff (unchanged by this MR).
import functools

from django.core.cache import cache


def ttl_cache(seconds, key):
    """Cache a function's return value in Redis under key(*args) for `seconds`."""
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            k = key(*args, **kwargs)
            hit = cache.get(k)
            if hit is not None:
                return hit
            value = fn(*args, **kwargs)
            cache.set(k, value, seconds)
            return value
        return wrapper
    return decorator
