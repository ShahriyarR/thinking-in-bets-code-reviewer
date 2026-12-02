# Context file (outside the diff): shop/settings/base.py (excerpt, unchanged by this MR)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("DB_NAME"),
        "HOST": env("DB_HOST"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        # No isolation_level override: Postgres default READ COMMITTED.
    }
}
