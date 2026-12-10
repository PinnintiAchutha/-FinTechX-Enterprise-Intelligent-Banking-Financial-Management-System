"""Views for simulated Debit and Credit Cards."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts_auth.models import UserRole
from apps.banking.models import BankAccount
from apps.customers.services import CustomerService
from apps.operations.services import AuditService

from .models import Card, CardStatus
from .serializers import CardChargeSerializer, CardSerializer, IssueCardSerializer
from .services import CardService


class CardViewSet(viewsets.ModelViewSet):
    serializer_class = CardSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["card_type", "network", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = Card.objects.select_related("customer", "account")
        if user.role in {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN}:
            return qs.all()
        return qs.filter(customer__user=user)

    def create(self, request, *args, **kwargs):
        serializer = IssueCardSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        account = BankAccount.objects.get(
            pk=serializer.validated_data["account_id"], customer=customer
        )
        card = CardService.issue_card(
            customer=customer,
            account=account,
            card_type=serializer.validated_data["card_type"],
            network=serializer.validated_data["network"],
            pin=serializer.validated_data["pin"],
            daily_limit=serializer.validated_data["daily_limit"],
            credit_limit=serializer.validated_data["credit_limit"],
        )
        AuditService.log(
            actor=request.user,
            action="CARD_ISSUED",
            resource_type="Card",
            resource_id=str(card.id),
            request=request,
        )
        return Response(CardSerializer(card).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="freeze")
    def freeze(self, request, pk=None):
        card = self.get_object()
        updated = CardService.set_status(card=card, status=CardStatus.FROZEN)
        return Response(CardSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="unfreeze")
    def unfreeze(self, request, pk=None):
        card = self.get_object()
        updated = CardService.set_status(card=card, status=CardStatus.ACTIVE)
        return Response(CardSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="block")
    def block(self, request, pk=None):
        card = self.get_object()
        updated = CardService.set_status(card=card, status=CardStatus.BLOCKED)
        return Response(CardSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="controls")
    def update_controls(self, request, pk=None):
        card = self.get_object()
        for field in ["online_payments_enabled", "international_enabled", "atm_enabled", "daily_limit"]:
            if field in request.data:
                setattr(card, field, request.data[field])
        card.save()
        return Response(CardSerializer(card).data)

    @action(detail=True, methods=["post"], url_path="change-pin")
    def change_pin(self, request, pk=None):
        card = self.get_object()
        CardService.change_pin(
            card=card,
            current_pin=request.data.get("current_pin", ""),
            new_pin=request.data.get("new_pin", ""),
        )
        return Response({"detail": "Card PIN updated."})

    @action(detail=True, methods=["post"], url_path="charge")
    def charge(self, request, pk=None):
        card = self.get_object()
        serializer = CardChargeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tx = CardService.charge_card(
            card=card,
            amount=serializer.validated_data["amount"],
            merchant_name=serializer.validated_data["merchant_name"],
            category=serializer.validated_data["category"],
            is_online=serializer.validated_data["is_online"],
            is_international=serializer.validated_data["is_international"],
            actor=request.user,
        )
        return Response({"transaction_reference": tx.reference, "amount": str(tx.amount)}, status=201)

    @action(detail=True, methods=["post"], url_path="repay")
    def repay(self, request, pk=None):
        card = self.get_object()
        updated = CardService.repay_credit_card(
            card=card, amount=request.data.get("amount", "0"), actor=request.user
        )
        return Response(CardSerializer(updated).data)
