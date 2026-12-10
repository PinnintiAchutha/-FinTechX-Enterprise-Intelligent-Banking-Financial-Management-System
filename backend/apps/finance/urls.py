"""URL routes for budgets and expenses."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BudgetViewSet, ExpenseViewSet

router = DefaultRouter()
router.register("budgets", BudgetViewSet, basename="budgets")
router.register("expenses", ExpenseViewSet, basename="expenses")

urlpatterns = [
    path("", include(router.urls)),
]
