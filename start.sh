#!/bin/bash
celery -A app.core.celery_app worker --loglevel=info --beat --concurrency=1 &
uvicorn app.main:app --host 0.0.0.0 --port 8000
