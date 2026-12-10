"""Request context middleware attaching trace IDs to responses."""
import uuid


class AuditContextMiddleware:
    """Attaches a unique X-Request-ID header for end-to-end audit correlation."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.trace_id = request.META.get("HTTP_X_REQUEST_ID") or str(uuid.uuid4())
        response = self.get_response(request)
        response["X-Request-ID"] = request.trace_id
        return response
