"""Celery tasks for loan EMI overdue processing."""
from celery import shared_task

from .services import LoanService


@shared_task
def process_overdue_emis() -> int:
    return LoanService.process_overdue_emis()
