# Production-Style Deployment Checklist

Complete these checks before promoting a release build of FinTechX:

## 1. Environment & Configuration
- [ ] `DJANGO_DEBUG=False` and strong unique `SECRET_KEY` configured.
- [ ] `ALLOWED_HOSTS`, CORS (`cors_policy.py`), and `SecurityHeadersMiddleware` verified.
- [ ] PostgreSQL and Redis credentials isolated in `.env` (never committed).

## 2. Database & Migrations
- [ ] `python manage.py makemigrations --check --dry-run` reports `No changes detected`.
- [ ] `python manage.py migrate` completes cleanly.
- [ ] Composite query indexes verified (`docs/DATABASE_OPTIMIZATION_GUIDE.md`).

## 3. ML Artifacts & Seed Data
- [ ] Local Scikit-learn `.joblib` artifacts present in `backend/ml_models/`.
- [ ] Drift baseline checks validated (`drift_monitor.py`).

## 4. Quality & Security Gates
- [ ] `python -m ruff check backend` passes with zero errors.
- [ ] `python -m pytest` passes without skipped or failing assertions.
- [ ] Frontend `npm run build` and `npm test` pass cleanly.
