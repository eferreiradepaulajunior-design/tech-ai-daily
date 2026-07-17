#!/usr/bin/env python3
"""
Cronjob - Atualizar Tech & AI Daily às 8h UTC-3 todo dia
Autor: Edson Ferreira
"""

import subprocess
import os
from datetime import datetime

# Diretório do projeto
PROJECT_DIR = "/root/tech-ai-blog"

# Script de coleta
FETCH_SCRIPT = os.path.join(PROJECT_DIR, "scripts", "fetch_news.py")

print(f"🕐 Executando coleta às {datetime.now()}...")

# Executar script
result = subprocess.run(
    ["python3", FETCH_SCRIPT],
    cwd=PROJECT_DIR,
    capture_output=True,
    text=True,
    timeout=600
)

print(result.stdout)
if result.stderr:
    print(f"⚠️ Erros: {result.stderr}")

print(f"✅ Coleta finalizada!")