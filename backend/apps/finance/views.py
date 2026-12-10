"""Views for Budget Management, Expense Tracking, and Personalized Spending Insights."""
from django.db.models import Sum
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts_auth.models import UserRole
from apps.customers.services import CustomerService

from .models import Budget, Expense
from .serializers import BudgetSerializer, ExpenseSerializer
from .services import ExpenseService


class BudgetViewSet(viewsets.ModelViewSet):
    serializer_class = BudgetSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "month", "year"]

    def get_queryset(self):
        return Budget.objects.filter(customer__user=self.request.user)

    def perform_create(self, serializer):
        customer = CustomerService.ensure_profile_for_user(user=self.request.user)
        serializer.save(customer=customer)

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        now = timezone.now().date()
        month = int(request.query_params.get("month", now.month))
        year = int(request.query_params.get("year", now.year))
        return Response(
            {
                "month": month,
                "year": year,
                "budgets": ExpenseService.get_budget_summary(
                    customer=customer, month=month, year=year
                ),
            }
        )


class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "expense_date"]
    search_fields = ["merchant", "description"]

    def get_queryset(self):
        if self.request.user.role in {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN}:
            return Expense.objects.all()
        return Expense.objects.filter(customer__user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        expense = ExpenseService.record_expense(
            customer=customer,
            account=serializer.validated_data.get("account"),
            category=serializer.validated_data["category"],
            merchant=serializer.validated_data["merchant"],
            amount=serializer.validated_data["amount"],
            expense_date=serializer.validated_data.get("expense_date"),
            description=serializer.validated_data.get("description", ""),
        )
        return Response(ExpenseSerializer(expense).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"], url_path="category-breakdown")
    def category_breakdown(self, request):
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        rows = (
            Expense.objects.filter(customer=customer)
            .values("category")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )
        return Response(
            [{"category": r["category"], "total": str(r["total"])} for r in rows]
        )
