"""Celery tasks for core banking interest accrual."""
from celery import shared_task

from .services import BankingService


@shared_task
def accrue_daily_interest() -> int:
    return BankingService.accrue_daily_interest()
