# Fix stored XSS via avatar URL (SEC-80)

SEC-80: users could set `avatar_url` to a crafted value that broke out of the `<img>`
attribute and ran script on profile pages.

Fix: we no longer put user-controlled URLs in the page at all. The server fetches the
avatar and serves it from our own domain at `/avatars/<user_id>`. A scheme allowlist
blocks `javascript:` and `data:` URLs.
