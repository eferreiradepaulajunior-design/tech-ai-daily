#!/bin/bash
# Iniciar Tech & AI Daily em background

cd /root/tech-ai-blog

# Matar processos antigos
pkill -f "python3 app.py"

# Iniciar em background
nohup python3 app.py > /var/log/tech-ai-daily.log 2>&1 &

echo "✅ Tech & AI Daily iniciado em background"
echo "📡 URL: https://hermes.waluthmkt.com.br/blog"
echo "📊 Logs: tail -f /var/log/tech-ai-daily.log"