"""Root URL routing for FinTechX API."""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health_check(_request):
    """Lightweight health check endpoint for Docker and load balancers."""
    return JsonResponse(
        {
            "status": "healthy",
            "service": "FinTechX Banking Core",
            "simulation_mode": True,
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health-check"),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/v1/auth/", include("apps.accounts_auth.urls")),
    path("api/v1/organization/", include("apps.organization.urls")),
    path("api/v1/customers/", include("apps.customers.urls")),
    path("api/v1/banking/", include("apps.banking.urls")),
    path("api/v1/transfers/", include("apps.transfers.urls")),
    path("api/v1/ledger/", include("apps.ledger.urls")),
    path("api/v1/loans/", include("apps.loans.urls")),
    path("api/v1/cards/", include("apps.cards.urls")),
    path("api/v1/payments/", include("apps.payments.urls")),
    path("api/v1/finance/", include("apps.finance.urls")),
    path("api/v1/risk/", include("apps.risk_fraud.urls")),
    path("api/v1/operations/", include("apps.operations.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
]
