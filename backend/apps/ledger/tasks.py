"""Celery tasks for automated daily financial reconciliation."""
from celery import shared_task

from .services import ReconciliationService


@shared_task
def run_daily_reconciliation() -> str:
    record = ReconciliationService.run_reconciliation(notes="Scheduled daily reconciliation")
    return f"{record.run_reference}:{record.status}"
