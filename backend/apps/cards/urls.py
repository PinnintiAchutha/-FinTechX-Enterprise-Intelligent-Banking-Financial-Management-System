"""URL routes for simulated cards."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CardViewSet

router = DefaultRouter()
router.register("", CardViewSet, basename="cards")

urlpatterns = [
    path("", include(router.urls)),
]
