"""Tests for Atomic Transfers, Idempotency, Beneficiaries, and Scheduled Transfers."""
from datetime import timedelta
from decimal import Decimal

import pytest
from apps.accounts_auth.services import AuthService
from apps.common.exceptions import (
    DuplicateIdempotencyError,
    InsufficientFundsError,
    ValidationDomainError,
)
from apps.transfers.models import (
    ScheduledTransfer,
    ScheduledTransferStatus,
    Transaction,
    TransferFrequency,
)
from apps.transfers.services import BeneficiaryService, ScheduledTransferService, TransferService
from django.utils import timezone


@pytest.mark.django_db
class TestTransfersAndIdempotency:
    def test_atomic_transfer_updates_both_accounts(self, funded_account, second_customer_account):
        res = TransferService.execute_transfer(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("1500.00"),
            description="Invoice #402",
            actor=funded_account.customer.user,
            idempotency_key="idem-trf-001",
        )
        funded_account.refresh_from_db()
        second_customer_account.refresh_from_db()
        assert funded_account.balance == Decimal("18500.00")
        assert second_customer_account.balance == Decimal("6500.00")
        assert res["status"] == "COMPLETED"

    def test_idempotency_prevents_duplicate_transfer(self, funded_account, second_customer_account):
        first = TransferService.execute_transfer(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("500.00"),
            actor=funded_account.customer.user,
            idempotency_key="idem-replay-key",
        )
        second = TransferService.execute_transfer(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("500.00"),
            actor=funded_account.customer.user,
            idempotency_key="idem-replay-key",
        )
        assert first["transfer_reference"] == second["transfer_reference"]
        funded_account.refresh_from_db()
        assert funded_account.balance == Decimal("19500.00")

    def test_idempotency_key_with_different_payload_raises_conflict(
        self, funded_account, second_customer_account
    ):
        TransferService.execute_transfer(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("100.00"),
            actor=funded_account.customer.user,
            idempotency_key="idem-conflict-key",
        )
        with pytest.raises(DuplicateIdempotencyError):
            TransferService.execute_transfer(
                source_account=funded_account,
                destination_account_number=second_customer_account.account_number,
                amount=Decimal("200.00"),
                actor=funded_account.customer.user,
                idempotency_key="idem-conflict-key",
            )

    def test_self_transfer_rejected(self, funded_account):
        with pytest.raises(ValidationDomainError):
            TransferService.execute_transfer(
                source_account=funded_account,
                destination_account_number=funded_account.account_number,
                amount=Decimal("50.00"),
                actor=funded_account.customer.user,
            )

    def test_insufficient_balance_transfer_rejected(self, funded_account, second_customer_account):
        with pytest.raises(InsufficientFundsError):
            TransferService.execute_transfer(
                source_account=funded_account,
                destination_account_number=second_customer_account.account_number,
                amount=Decimal("24000.00"),
                actor=funded_account.customer.user,
            )

    def test_daily_transfer_limit_enforced(self, funded_account, second_customer_account):
        funded_account.daily_transfer_limit = Decimal("1000.00")
        funded_account.save(update_fields=["daily_transfer_limit"])
        TransferService.execute_transfer(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("800.00"),
            actor=funded_account.customer.user,
        )
        with pytest.raises(ValidationDomainError):
            TransferService.execute_transfer(
                source_account=funded_account,
                destination_account_number=second_customer_account.account_number,
                amount=Decimal("300.00"),
                actor=funded_account.customer.user,
            )

    @pytest.mark.parametrize(
        "frequency,expected_status",
        [
            (TransferFrequency.ONCE, ScheduledTransferStatus.COMPLETED),
            (TransferFrequency.WEEKLY, ScheduledTransferStatus.ACTIVE),
            (TransferFrequency.MONTHLY, ScheduledTransferStatus.ACTIVE),
        ],
    )
    def test_scheduled_transfer_execution(
        self, funded_account, second_customer_account, frequency, expected_status
    ):
        sched = ScheduledTransfer.objects.create(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("100.00"),
            frequency=frequency,
            next_run_at=timezone.now() - timedelta(minutes=5),
            description="Auto payout",
        )
        processed = ScheduledTransferService.run_due_transfers()
        assert processed == 1
        sched.refresh_from_db()
        assert sched.status == expected_status
        assert sched.executions_count == 1

    def test_beneficiary_and_transfer_api_endpoints(
        self, api_client, funded_account, second_customer_account
    ):
        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        ben_res = api_client.post(
            "/api/v1/transfers/beneficiaries/",
            {
                "nickname": "Recipient Co",
                "account_number": second_customer_account.account_number,
                "bank_name": "FinTechX Core Bank",
                "ifsc_or_routing": "FXUS0001",
            },
            format="json",
        )
        assert ben_res.status_code == 201
        assert ben_res.data["is_internal"] is True

        trf_res = api_client.post(
            "/api/v1/transfers/execute/",
            {
                "source_account_id": str(funded_account.id),
                "destination_account_number": second_customer_account.account_number,
                "amount": "325.00",
                "description": "API transfer test",
                "idempotency_key": "api-idem-999",
                "channel": "WEB",
            },
            format="json",
        )
        assert trf_res.status_code == 201
        tx_res = api_client.get("/api/v1/transfers/transactions/?search=API+transfer+test")
        assert tx_res.status_code == 200
        assert tx_res.data["count"] >= 1
        assert BeneficiaryService is not None
        assert Transaction.objects.filter(account=funded_account).exists()
