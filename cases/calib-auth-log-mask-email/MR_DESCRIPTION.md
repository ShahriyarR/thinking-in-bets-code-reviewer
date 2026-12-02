# Mask emails in auth logs

Failed-login and password-reset log lines contained the full email address (SEC-208).
They now log `j***@example.com`. Added a small helper + tests.
