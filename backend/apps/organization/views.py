"""Views for Branch and Employee management."""
from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts_auth.permissions import IsBranchManagerOrAdmin, IsEmployeeOrAbove
from apps.accounts_auth.services import AuthService
from apps.operations.services import AuditService

from .models import Branch, Employee
from .serializers import BranchSerializer, CreateStaffUserSerializer, EmployeeSerializer


class BranchViewSet(viewsets.ModelViewSet):
    queryset = Branch.objects.select_related("manager").all()
    serializer_class = BranchSerializer
    filterset_fields = ["city", "state", "is_active"]
    search_fields = ["code", "name", "city", "ifsc_or_routing"]

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [IsAuthenticated()]
        return [IsBranchManagerOrAdmin()]

    def perform_create(self, serializer):
        branch = serializer.save()
        AuditService.log(
            actor=self.request.user,
            action="BRANCH_CREATED",
            resource_type="Branch",
            resource_id=str(branch.id),
            request=self.request,
        )


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related("user", "branch").all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsEmployeeOrAbove]
    filterset_fields = ["branch", "department", "is_active"]
    search_fields = ["employee_code", "user__email", "user__first_name", "user__last_name"]

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy", "onboard_staff"}:
            return [IsBranchManagerOrAdmin()]
        return [IsEmployeeOrAbove()]

    @action(detail=False, methods=["post"], url_path="onboard")
    @transaction.atomic
    def onboard_staff(self, request):
        serializer = CreateStaffUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = AuthService.register_user(
            email=data["email"],
            username=data["username"],
            password=data["password"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            role=data["role"],
        )
        employee = Employee.objects.create(
            user=user,
            employee_code=data["employee_code"],
            branch=data.get("branch"),
            department=data["department"],
            designation=data["designation"],
        )
        AuditService.log(
            actor=request.user,
            action="EMPLOYEE_ONBOARDED",
            resource_type="Employee",
            resource_id=str(employee.id),
            request=request,
        )
        return Response(EmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)
