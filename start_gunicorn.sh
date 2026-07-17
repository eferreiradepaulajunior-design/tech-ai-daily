#!/bin/bash
# Tech & AI Daily - Start Gunicorn
# Autor: Edson Ferreira

cd /root/tech-ai-blog

# Matar processo anterior
pkill -f "gunicorn app:app"

# Iniciar Gunicorn (sem --keepalive, não suportado)
/usr/local/lib/hermes-agent/venv/bin/gunicorn \
  --workers 4 \
  --worker-class sync \
  --threads 2 \
  --bind 0.0.0.0:5001 \
  --timeout 120 \
  --max-requests 1000 \
  --max-requests-jitter 50 \
  --access-logfile /var/log/gunicorn-tech-ai.log \
  --error-logfile /var/log/gunicorn-tech-ai-error.log \
  --log-level info \
  --capture-output \
  app:app