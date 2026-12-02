# Context file (outside the diff): deploy/release.sh (unchanged by this MR)
#!/usr/bin/env bash
# Runs once per deploy as a Kubernetes Job (activeDeadlineSeconds: 3600) before pods roll.
set -euo pipefail

# Migrations may legitimately run longer than a web request.
DB_STATEMENT_TIMEOUT_MS=0 python manage.py migrate --noinput
python manage.py collectstatic --noinput
