.PHONY: run dev test worker init-db fmt
run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

dev:
	UVICORN_RELOAD_DELAY=0.3 uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

worker:
	celery -A app.services.celery_app.app worker --loglevel=info

test:
	pytest

fmt:
	black .

init-db:
	python scripts/seed.py --init-db
