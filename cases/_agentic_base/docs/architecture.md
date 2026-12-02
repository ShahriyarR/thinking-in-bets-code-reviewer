# Architecture

Django monolith, Postgres, Redis cache, Celery for background work.
Cron jobs live in `jobs/` and are scheduled in `ops/cron.yaml`.
