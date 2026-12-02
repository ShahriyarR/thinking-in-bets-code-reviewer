# Context file (outside the diff): deploy/gunicorn.conf.py (unchanged by this MR)
bind = "0.0.0.0:8000"
worker_class = "gthread"
workers = 4
threads = 8
timeout = 30
graceful_timeout = 30
