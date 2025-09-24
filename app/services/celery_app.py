from celery import Celery
from app.core.config import settings
app = Celery('vm_admin')
app.conf.broker_url = settings.broker_url
app.conf.result_backend = settings.result_backend
