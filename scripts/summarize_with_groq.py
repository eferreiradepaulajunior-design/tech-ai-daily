#!/usr/bin/env python3
"""
Resumir notícias com LLM (Groq ou NVIDIA Nemotron)
Autor: Edson Ferreira
Data: 2026-07-14
"""

import json
import sys
import os
import time

# Adicionar scripts ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from summarize_with_llm import summarize_text

# Carregar notícias
with open('/root/tech-ai-blog/data/news.json', 'r', encoding='utf-8') as f:
    news = json.load(f)

print(f"📝 Resumindo {len(news)} notícias com LLM...")
print(f"")

# Processar notícias
for i, article in enumerate(news, 1):
    print(f"📄 [{i}/{len(news)}] {article['title'][:50]}...")

    try:
        # Resumir com LLM (usa provider configurado)
        summary = summarize_text(
            f"{article['title']}. {article.get('summary', '')}",
            max_tokens=120
        )

        # Limpar e validar
        if summary and len(summary.strip()) > 0:
            summary = summary.strip()
            if len(summary) > 120:
                summary = summary[:117] + "..."
        else:
            # Fallback
            summary = article.get('summary', '')[:117] + "..."

        article['ai_summary'] = summary
        print(f"   ✅ {summary}")

    except Exception as e:
        print(f"   ❌ Erro: {e}")
        article['ai_summary'] = article.get('summary', '')[:117] + "..."

    # Pequeno delay para evitar rate limits
    if i % 5 == 0:
        time.sleep(1)

# Salvar notícias atualizadas
with open('/root/tech-ai-blog/data/news.json', 'w', encoding='utf-8') as f:
    json.dump(news, f, ensure_ascii=False, indent=2)

print(f"")
print(f"✅ Todos os resumos salvos!")
print(f"📁 Arquivo: /root/tech-ai-blog/data/news.json")