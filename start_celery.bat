@echo off
echo Starting Celery Worker...
echo Run this in a separate terminal for Beat scheduler:
echo   celery -A celery_worker.celery beat --loglevel=info
echo.
cd backend
celery -A celery_worker.celery worker --loglevel=info -P solo
