"""Celery tasks for scheduled transfers."""
from celery import shared_task

from .services import ScheduledTransferService


@shared_task
def execute_due_scheduled_transfers() -> int:
    return ScheduledTransferService.run_due_transfers()
