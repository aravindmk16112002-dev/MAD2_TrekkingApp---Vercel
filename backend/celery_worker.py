"""
Celery worker entry point.

Usage:
    celery -A celery_worker.celery worker --loglevel=info -P solo
    celery -A celery_worker.celery beat   --loglevel=info
"""
from dotenv import load_dotenv
load_dotenv()

# create_app() wires Celery internally and stores it in app.celery
from app import create_app

flask_app = create_app()
celery = flask_app.celery
