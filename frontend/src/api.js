// Centralized API client for the decoupled Django backend.
//
// It talks to the API on its OWN origin (cross-origin), carrying Django's
// session cookie and CSRF token the way Django expects:
//   - credentials: "include"  -> send/receive cookies cross-origin
//   - X-CSRFToken header       -> echo the csrftoken cookie on unsafe methods
// The backend's CORS_ALLOW_CREDENTIALS + CORS_ALLOWED_ORIGINS make this work.

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

function getCookie(name) {
  const match = document.cookie.match("(^|;)\\s*" + name + "\\s*=\\s*([^;]+)");
  return match ? decodeURIComponent(match.pop()) : null;
}

async function request(path, { method = "GET", body } = {}) {
  const headers = {};
  if (body != null) headers["Content-Type"] = "application/json";

  // Django enforces CSRF on unsafe methods. Read the token from the cookie
  // (set by ensureCsrf()) and echo it back in the header.
  if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
    const token = getCookie("csrftoken");
    if (token) headers["X-CSRFToken"] = token;
  }

  const res = await fetch(API_BASE + path, {
    method,
    headers,
    credentials: "include",
    body: body != null ? JSON.stringify(body) : undefined,
  });

  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(data?.detail || `Request failed (${res.status})`);
  }
  return data;
}

// Prime the csrftoken cookie. Call once on load, before any write or login.
export function ensureCsrf() {
  return request("/api/auth/csrf/");
}

export const auth = {
  me: () => request("/api/auth/me/"),
  login: (username, password) =>
    request("/api/auth/login/", { method: "POST", body: { username, password } }),
  logout: () => request("/api/auth/logout/", { method: "POST" }),
};

export const patients = {
  list: ({ includeDeleted = false } = {}) =>
    request(`/api/patients/${includeDeleted ? "?include_deleted=1" : ""}`),
  create: (patient) => request("/api/patients/", { method: "POST", body: patient }),
  remove: (legacyId) => request(`/api/patients/${legacyId}/`, { method: "DELETE" }),
};
