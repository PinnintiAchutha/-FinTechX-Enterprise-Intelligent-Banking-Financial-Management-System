"""Security response headers middleware for FinTechX banking endpoints."""


class SecurityHeadersMiddleware:
    """Attach defensive HTTP security headers to every response."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault(
            "Permissions-Policy", "geolocation=(), microphone=(), camera=()"
        )
        if request.path.startswith("/api/"):
            response.setdefault("Cache-Control", "no-store, no-cache, must-revalidate")
            response.setdefault("Pragma", "no-cache")
        return response
