"""Serializers for Branch and Employee management."""
from rest_framework import serializers

from apps.accounts_auth.models import User, UserRole

from .models import Branch, Employee


class BranchSerializer(serializers.ModelSerializer):
    manager_email = serializers.EmailField(source="manager.email", read_only=True)
    employee_count = serializers.IntegerField(source="employees.count", read_only=True)
    customer_count = serializers.IntegerField(source="customers.count", read_only=True)

    class Meta:
        model = Branch
        fields = [
            "id",
            "code",
            "name",
            "city",
            "state",
            "country",
            "address",
            "phone",
            "ifsc_or_routing",
            "manager",
            "manager_email",
            "is_active",
            "monthly_target_volume",
            "employee_count",
            "customer_count",
            "created_at",
        ]


class EmployeeSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    role = serializers.CharField(source="user.role", read_only=True)
    branch_name = serializers.CharField(source="branch.name", read_only=True)

    class Meta:
        model = Employee
        fields = [
            "id",
            "user",
            "user_email",
            "full_name",
            "role",
            "employee_code",
            "branch",
            "branch_name",
            "department",
            "designation",
            "hire_date",
            "is_active",
            "created_at",
        ]


class CreateStaffUserSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField(max_length=64)
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=80)
    last_name = serializers.CharField(max_length=80)
    role = serializers.ChoiceField(
        choices=[UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.RISK_ANALYST]
    )
    employee_code = serializers.CharField(max_length=24)
    branch = serializers.PrimaryKeyRelatedField(queryset=Branch.objects.all(), required=False, allow_null=True)
    department = serializers.CharField(max_length=80, default="Retail Banking")
    designation = serializers.CharField(max_length=80, default="Relationship Officer")

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("User with this email already exists.")
        return value
