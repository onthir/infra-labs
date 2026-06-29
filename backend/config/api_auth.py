"""
Minimal session-auth endpoints for the decoupled frontend.

Deliberately small and self-contained: this is the seam where university SSO
replaces local login later. To move to OIDC/SAML, change these views (or add
a parallel flow) without touching the patients API or its permissions.

Flow the frontend uses:
  1. GET  /api/auth/csrf/    -> sets the csrftoken cookie
  2. POST /api/auth/login/   -> {username, password}, starts a session
  3. GET  /api/auth/me/      -> who am I (for rehydrating UI on reload)
  4. POST /api/auth/logout/  -> ends the session
"""
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


def _user_payload(user):
    if not user.is_authenticated:
        return {"isAuthenticated": False}
    return {
        "isAuthenticated": True,
        "username": user.get_username(),
        "isStaff": user.is_staff,
    }


@ensure_csrf_cookie
def csrf(request):
    """Plain Django view so ensure_csrf_cookie reliably sets the cookie."""
    return JsonResponse({"detail": "CSRF cookie set."})


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get("username")
    password = request.data.get("password")
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({"detail": "Invalid username or password."}, status=400)
    login(request, user)
    return Response(_user_payload(user))


@api_view(["POST"])
def logout_view(request):
    logout(request)
    return Response({"isAuthenticated": False})


@api_view(["GET"])
@permission_classes([AllowAny])
def me(request):
    return Response(_user_payload(request.user))
