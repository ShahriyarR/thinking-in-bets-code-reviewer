from django.conf import settings


def enabled(name: str, customer=None) -> bool:
    return name in getattr(settings, "ENABLED_FLAGS", set())
