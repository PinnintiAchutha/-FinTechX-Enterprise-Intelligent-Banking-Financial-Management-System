"""API views for authentication, profile, MFA, and RBAC user management."""
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.common.exceptions import ValidationDomainError
from apps.operations.services import AuditService

from .models import User
from .permissions import IsAdminRole
from .serializers import (
    AdminUserManageSerializer,
    ChangePasswordSerializer,
    LoginSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserSummarySerializer,
)
from .services import AuthService


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.register_user(**serializer.validated_data)
        tokens = AuthService.issue_tokens(user)
        AuditService.log(
            actor=user,
            action="USER_REGISTERED",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response(
            {"user": UserSummarySerializer(user).data, "tokens": tokens},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ip = request.META.get("REMOTE_ADDR")
        user = AuthService.authenticate_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            ip_address=ip,
        )
        if user.mfa_enabled:
            mfa_code = serializer.validated_data.get("mfa_code", "").strip()
            if not mfa_code:
                challenge = AuthService.create_mfa_challenge(user, purpose="LOGIN")
                return Response(
                    {
                        "mfa_required": True,
                        "simulated_otp_preview": challenge.code,
                        "message": "MFA code generated (simulated locally).",
                    },
                    status=status.HTTP_202_ACCEPTED,
                )
            AuthService.verify_mfa_challenge(user, mfa_code, purpose="LOGIN")

        tokens = AuthService.issue_tokens(user)
        AuditService.log(
            actor=user,
            action="USER_LOGIN",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response({"user": UserSummarySerializer(user).data, "tokens": tokens})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception as exc:
                AuditService.log(
                    actor=request.user,
                    action="TOKEN_BLACKLIST_SKIPPED",
                    resource_type="User",
                    resource_id=str(request.user.id),
                    metadata={"reason": str(exc)},
                    status="WARNING",
                )
        AuditService.log(
            actor=request.user,
            action="USER_LOGOUT",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"detail": "Logged out successfully."})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        AuditService.log(
            actor=request.user,
            action="PROFILE_UPDATED",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response(UserSummarySerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            raise ValidationDomainError("Current password is incorrect.")
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password", "updated_at"])
        AuditService.log(
            actor=request.user,
            action="PASSWORD_CHANGED",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"detail": "Password updated successfully."})


class AdminUserViewSet(viewsets.ModelViewSet):
    """Admin-only user directory and RBAC role assignment."""

    queryset = User.objects.all().order_by("-created_at")
    serializer_class = AdminUserManageSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = ["role", "is_active"]
    search_fields = ["email", "username", "first_name", "last_name"]


class CustomTokenRefreshView(TokenRefreshView):
    permission_classes = [AllowAny]
