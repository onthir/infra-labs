"""Root URL configuration."""
from django.contrib import admin
from django.urls import include, path

from config import api_auth

urlpatterns = [
    path("admin/", admin.site.urls),
    # Patient CRUD API (router lives in the app, per its own routing).
    path("api/", include("patients.urls")),
    # Session-auth endpoints for the decoupled frontend.
    path("api/auth/csrf/", api_auth.csrf, name="auth-csrf"),
    path("api/auth/login/", api_auth.login_view, name="auth-login"),
    path("api/auth/logout/", api_auth.logout_view, name="auth-logout"),
    path("api/auth/me/", api_auth.me, name="auth-me"),
    # DRF browsable-API login/logout (handy while developing).
    path("api-auth/", include("rest_framework.urls")),
]
