"""
Production settings.

Everything sensitive comes from real environment variables. Several have NO
default, so a misconfigured deploy fails loudly at startup instead of running
insecurely.
"""
from .base import *  # noqa: F401,F403
from .base import env

DEBUG = False

# Required: no default -> ImproperlyConfigured if unset.
SECRET_KEY = env("DJANGO_SECRET_KEY")

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[])

# Frontend origin(s), set per deployment.
CORS_ALLOWED_ORIGINS = env.list("DJANGO_CORS_ALLOWED_ORIGINS", default=[])
CORS_ALLOW_CREDENTIALS = True
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])

# HTTPS hardening. Assumes TLS terminates at a reverse proxy that sets
# X-Forwarded-Proto.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = False  # JS must read the token to echo it back
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 365
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# If the frontend is served from a DIFFERENT site than the API in production
# (e.g. app.uni.edu vs api.uni.edu), set both cookies to SameSite="None"
# (requires the Secure flags above). Serving both from one site is simpler
# and avoids this entirely.
