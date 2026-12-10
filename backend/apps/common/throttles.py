"""Scoped DRF rate-limiting throttle classes for sensitive banking endpoints."""
from rest_framework.throttling import SimpleRateThrottle, UserRateThrottle


class LoginBurstThrottle(SimpleRateThrottle):
    scope = "login_burst"
    rate = "10/minute"

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class TransferRateThrottle(UserRateThrottle):
    scope = "transfer_ops"
    rate = "30/minute"


class ExportRateThrottle(UserRateThrottle):
    scope = "export_ops"
    rate = "15/minute"


class MLInferenceThrottle(UserRateThrottle):
    scope = "ml_inference"
    rate = "40/minute"
