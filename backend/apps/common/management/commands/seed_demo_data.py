"""Idempotent demo data seeder for FinTechX Enterprise Banking System."""
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts_auth.models import User, UserRole
from apps.accounts_auth.services import AuthService
from apps.banking.models import AccountType
from apps.banking.services import BankingService
from apps.cards.models import CardNetwork, CardType
from apps.cards.services import CardService
from apps.customers.models import DocumentType, KYCStatus
from apps.customers.services import CustomerService
from apps.finance.models import Budget, ExpenseCategory
from apps.finance.services import ExpenseService
from apps.ledger.services import LedgerService, ReconciliationService
from apps.loans.models import LoanProduct
from apps.loans.services import LoanService
from apps.ml_engine.train_models import train_and_save_all_models
from apps.operations.services import SupportService
from apps.organization.models import Branch, Employee
from apps.payments.services import PaymentService
from apps.risk_fraud.services import RiskFraudService
from apps.transfers.services import BeneficiaryService, TransferService

DEMO_PASSWORD = "FinTechX@2026!"


class Command(BaseCommand):
    help = "Seed realistic simulated banking data across all FinTechX modules."

    def handle(self, *args, **options):
        train_and_save_all_models()
        LedgerService.ensure_chart_of_accounts()
        LoanService.ensure_default_products()

        if User.objects.filter(email="customer@fintechx.demo").exists():
            self.stdout.write(self.style.WARNING("Demo data already exists; skipping."))
            return

        # 1. Create Staff & Demo Users
        admin = AuthService.register_user(
            email="admin@fintechx.demo",
            username="admin_fintechx",
            password=DEMO_PASSWORD,
            first_name="Elena",
            last_name="Vance",
            role=UserRole.ADMIN,
        )
        manager = AuthService.register_user(
            email="manager@fintechx.demo",
            username="branch_mgr",
            password=DEMO_PASSWORD,
            first_name="Marcus",
            last_name="Sterling",
            role=UserRole.BRANCH_MANAGER,
        )
        employee = AuthService.register_user(
            email="employee@fintechx.demo",
            username="bank_officer",
            password=DEMO_PASSWORD,
            first_name="Priya",
            last_name="Nair",
            role=UserRole.EMPLOYEE,
        )
        analyst = AuthService.register_user(
            email="analyst@fintechx.demo",
            username="risk_analyst",
            password=DEMO_PASSWORD,
            first_name="Julian",
            last_name="Cross",
            role=UserRole.RISK_ANALYST,
        )
        cust_user = AuthService.register_user(
            email="customer@fintechx.demo",
            username="alex_morgan",
            password=DEMO_PASSWORD,
            first_name="Alex",
            last_name="Morgan",
            role=UserRole.CUSTOMER,
        )
        bob_user = AuthService.register_user(
            email="bob@fintechx.demo",
            username="bob_chen",
            password=DEMO_PASSWORD,
            first_name="Bob",
            last_name="Chen",
            role=UserRole.CUSTOMER,
        )

        # 2. Branches & Employees
        nyc = Branch.objects.create(
            code="NYC-001",
            name="Manhattan Flagship Branch",
            city="New York",
            state="NY",
            address="350 Fifth Avenue, Suite 4200",
            phone="+1-212-555-0101",
            ifsc_or_routing="FXUSNYC01",
            manager=manager,
            monthly_target_volume=Decimal("2500000.00"),
        )
        sfo = Branch.objects.create(
            code="SFO-002",
            name="Silicon Valley Digital Hub",
            city="San Francisco",
            state="CA",
            address="525 Market Street, Floor 18",
            phone="+1-415-555-0142",
            ifsc_or_routing="FXUSSFO02",
            manager=manager,
            monthly_target_volume=Decimal("1800000.00"),
        )
        Employee.objects.create(
            user=manager,
            employee_code="EMP-1001",
            branch=nyc,
            department="Branch Leadership",
            designation="Regional Branch Manager",
        )
        Employee.objects.create(
            user=employee,
            employee_code="EMP-1002",
            branch=nyc,
            department="Retail Banking",
            designation="Senior Relationship Officer",
        )
        Employee.objects.create(
            user=analyst,
            employee_code="EMP-1003",
            branch=sfo,
            department="Risk & AML",
            designation="Principal Fraud & Risk Analyst",
        )

        # 3. Customers & KYC
        alex = CustomerService.ensure_profile_for_user(user=cust_user, branch=nyc)
        alex.branch = nyc
        alex.annual_income = Decimal("125000.00")
        alex.occupation = "Staff Product Engineer"
        alex.city = "New York"
        alex.state = "NY"
        alex.save()

        bob = CustomerService.ensure_profile_for_user(user=bob_user, branch=sfo)
        bob.branch = sfo
        bob.annual_income = Decimal("92000.00")
        bob.occupation = "Solutions Architect"
        bob.city = "San Francisco"
        bob.state = "CA"
        bob.save()

        doc_alex = CustomerService.submit_kyc_document(
            customer=alex,
            document_type=DocumentType.PASSPORT,
            document_number="US9823412",
        )
        CustomerService.review_kyc_document(
            document=doc_alex,
            reviewer=employee,
            decision=KYCStatus.VERIFIED,
            notes="Verified simulated identity document.",
        )
        CustomerService.submit_kyc_document(
            customer=bob,
            document_type=DocumentType.DRIVERS_LICENSE,
            document_number="CA7732190",
        )

        # 4. Accounts, FD, RD, Transfers, Beneficiaries
        alex_sav = BankingService.open_account(
            customer=alex,
            account_type=AccountType.SAVINGS,
            initial_deposit=Decimal("42500.00"),
            nickname="Primary High-Yield Savings",
            branch=nyc,
            actor=cust_user,
        )
        alex_cur = BankingService.open_account(
            customer=alex,
            account_type=AccountType.CURRENT,
            initial_deposit=Decimal("18400.00"),
            nickname="Everyday Checking",
            branch=nyc,
            actor=cust_user,
        )
        bob_sav = BankingService.open_account(
            customer=bob,
            account_type=AccountType.SAVINGS,
            initial_deposit=Decimal("15200.00"),
            nickname="Bob Core Savings",
            branch=sfo,
            actor=bob_user,
        )
        BankingService.open_fixed_deposit(
            customer=alex,
            source_account=alex_sav,
            principal_amount=Decimal("10000.00"),
            tenure_months=24,
            auto_renew=True,
            actor=cust_user,
        )
        BankingService.open_recurring_deposit(
            customer=alex,
            source_account=alex_cur,
            monthly_installment=Decimal("500.00"),
            tenure_months=12,
        )

        BeneficiaryService.add_beneficiary(
            customer=alex,
            nickname="Bob Chen Savings",
            account_number=bob_sav.account_number,
            bank_name="FinTechX Core Bank",
            ifsc="FXUSSFO02",
        )
        TransferService.execute_transfer(
            source_account=alex_cur,
            destination_account_number=bob_sav.account_number,
            amount=Decimal("1250.00"),
            description="Shared Cloud Infrastructure Split",
            actor=cust_user,
            idempotency_key="demo-seed-trf-001",
        )

        # 5. Loans & EMI
        personal_prod = LoanProduct.objects.get(code="PERSONAL")
        loan_app = LoanService.submit_application(
            customer=alex,
            product=personal_prod,
            disbursement_account=alex_cur,
            requested_amount=Decimal("15000.00"),
            tenure_months=24,
            purpose="Home Office & Solar Upgrade",
            annual_income_declared=Decimal("125000.00"),
            existing_monthly_debt=Decimal("450.00"),
        )
        LoanService.decide_and_disburse(
            application=loan_app,
            reviewer=employee,
            decision="APPROVE",
            notes="Strong DTI and verified KYC.",
        )

        # 6. Cards, Payments, Refunds, Budgets, Expenses
        debit_card = CardService.issue_card(
            customer=alex,
            account=alex_cur,
            card_type=CardType.DEBIT,
            network=CardNetwork.VISA,
            pin="4321",
        )
        credit_card = CardService.issue_card(
            customer=alex,
            account=alex_cur,
            card_type=CardType.CREDIT,
            network=CardNetwork.MASTERCARD,
            pin="8765",
            credit_limit=Decimal("15000.00"),
        )

        now_date = timezone.now().date()
        for cat, lim in [
            (ExpenseCategory.GROCERIES, Decimal("900.00")),
            (ExpenseCategory.DINING, Decimal("500.00")),
            (ExpenseCategory.UTILITIES, Decimal("400.00")),
            (ExpenseCategory.SHOPPING, Decimal("750.00")),
        ]:
            Budget.objects.create(
                customer=alex,
                category=cat,
                month=now_date.month,
                year=now_date.year,
                limit_amount=lim,
            )

        CardService.charge_card(
            card=debit_card,
            amount=Decimal("184.50"),
            merchant_name="Whole Foods Market",
            category=ExpenseCategory.GROCERIES,
            actor=cust_user,
        )
        CardService.charge_card(
            card=credit_card,
            amount=Decimal("420.00"),
            merchant_name="TechGear Direct",
            category=ExpenseCategory.SHOPPING,
            actor=cust_user,
        )
        payment = PaymentService.process_gateway_payment(
            customer=alex,
            account=alex_cur,
            merchant_name="Metro Fiber Utilities",
            merchant_category=ExpenseCategory.UTILITIES,
            amount=Decimal("145.00"),
            actor=cust_user,
        )
        PaymentService.process_refund(
            payment=payment,
            amount=Decimal("25.00"),
            reason="Promotional billing adjustment",
            processed_by=employee,
        )
        ExpenseService.record_expense(
            customer=alex,
            account=alex_cur,
            category=ExpenseCategory.DINING,
            merchant="Blue Bottle Bistro",
            amount=Decimal("92.00"),
            description="Team lunch",
        )

        # 7. Risk, Credit Score, Compliance, Support, Statement & Reconciliation
        RiskFraudService.assess_customer_risk(customer=alex, analyst=analyst)
        RiskFraudService.assess_customer_risk(customer=bob, analyst=analyst)
        RiskFraudService.generate_compliance_report(
            period_start=now_date - timedelta(days=30),
            period_end=now_date,
            actor=analyst,
        )
        BankingService.generate_statement(
            account=alex_cur,
            period_start=now_date - timedelta(days=30),
            period_end=now_date,
        )
        SupportService.create_ticket(
            user=cust_user,
            subject="Enable international travel notice on Visa Debit",
            description="Traveling to London next week; please keep travel alerts active.",
            category="CARDS",
            priority="LOW",
        )
        ReconciliationService.run_reconciliation(
            triggered_by=admin,
            notes="Initial demo ledger & sub-ledger reconciliation",
        )
        self.stdout.write(self.style.SUCCESS("FinTechX demo dataset seeded successfully."))
