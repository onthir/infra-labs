"""Local development settings."""
from .base import *  # noqa: F401,F403
from .base import env

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

SECRET_KEY = env("DJANGO_SECRET_KEY", default="dev-insecure-key-not-for-production")

# The Vite dev server (http://localhost:5173) is a different ORIGIN from the
# API (http://localhost:8000), so the browser applies CORS. Allow that origin
# and allow credentials so the session + CSRF cookies ride along.
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
CORS_ALLOW_CREDENTIALS = True

# CSRF: the frontend reads the csrftoken cookie and echoes it in the
# X-CSRFToken header on unsafe requests. Trust these origins to do so.
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# Note on cookies in dev: different PORTS are still the same SITE (localhost),
# so SameSite=Lax cookies are sent on these cross-origin XHRs. CSRF cookie is
# not HttpOnly because JavaScript must read it to echo it back.
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = False
