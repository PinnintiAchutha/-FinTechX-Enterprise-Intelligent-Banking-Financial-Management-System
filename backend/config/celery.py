"""Celery configuration for FinTechX asynchronous banking tasks."""
import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"config.settings.{os.environ.get('DJANGO_ENV', 'dev')}")

app = Celery("fintechx")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "execute-due-scheduled-transfers": {
        "task": "apps.transfers.tasks.execute_due_scheduled_transfers",
        "schedule": crontab(minute="*/15"),
    },
    "daily-interest-accrual": {
        "task": "apps.banking.tasks.accrue_daily_interest",
        "schedule": crontab(hour=0, minute=15),
    },
    "daily-financial-reconciliation": {
        "task": "apps.ledger.tasks.run_daily_reconciliation",
        "schedule": crontab(hour=1, minute=0),
    },
    "daily-emi-overdue-check": {
        "task": "apps.loans.tasks.process_overdue_emis",
        "schedule": crontab(hour=2, minute=0),
    },
}
