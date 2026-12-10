"""Django management command to generate synthetic datasets and train local ML models."""
import json

from django.core.management.base import BaseCommand

from apps.ml_engine.train_models import train_and_save_all_models


class Command(BaseCommand):
    help = "Generate synthetic banking datasets and train local Scikit-learn Joblib models."

    def handle(self, *args, **options):
        metrics = train_and_save_all_models()
        self.stdout.write(self.style.SUCCESS("Trained FinTechX local ML models:"))
        self.stdout.write(json.dumps(metrics, indent=2))
