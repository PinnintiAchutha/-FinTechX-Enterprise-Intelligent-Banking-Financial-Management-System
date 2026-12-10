# Contributing Guide – FinTechX

## Branching & Pull Request Workflow
1. Create an independent feature, fix, test, or docs branch from `main` (`feat/<topic>`, `fix/<topic>`, `test/<topic>`, `docs/<topic>`).
2. Keep changes focused on a single cohesive module or feature.
3. Follow clean architecture: place business logic in `services.py`, validation in serializers/domain services, and wrap financial mutations in `@transaction.atomic` with `Decimal` arithmetic.
4. Run backend linting (`ruff`, `black`), Pytest (`pytest`), and frontend build/tests (`npm run build`, `npm test`) before opening a PR.
5. Include a clear PR title, implementation summary, affected endpoints/models, and test evidence.
