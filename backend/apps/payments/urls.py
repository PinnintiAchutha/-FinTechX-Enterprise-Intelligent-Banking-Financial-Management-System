"""URL routes for payments and refunds."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PaymentGatewayViewSet, RefundViewSet

router = DefaultRouter()
router.register("gateway", PaymentGatewayViewSet, basename="payment-gateway")
router.register("refunds", RefundViewSet, basename="refunds")

urlpatterns = [
    path("", include(router.urls)),
]
