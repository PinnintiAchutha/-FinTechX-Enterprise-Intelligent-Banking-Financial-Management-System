"""URL routes for customers and KYC verification."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CustomerViewSet, KYCDocumentViewSet

router = DefaultRouter()
router.register("profiles", CustomerViewSet, basename="customers")
router.register("kyc", KYCDocumentViewSet, basename="kyc-documents")

urlpatterns = [
    path("", include(router.urls)),
]
