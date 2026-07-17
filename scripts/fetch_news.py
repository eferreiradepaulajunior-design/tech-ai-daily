#!/usr/bin/env python3
"""
Coletor de Notícias IA e Tecnologia - OTIMIZADO
Fontes: TLDR AI, TechCrunch, MIT Technology Review, The Verge, OpenAI Blog
Autor: Edson Ferreira
Data: 2026-07-12
Otimizações: timeout, threading, menos artigos por fonte
"""

import feedparser
import requests
from datetime import datetime
import json
import os
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Diretório de dados
DATA_DIR = "/root/tech-ai-blog/data"
os.makedirs(DATA_DIR, exist_ok=True)

DATA_FILE = f"{DATA_DIR}/news.json"

# Fontes de RSS - reduzido para as principais
RSS_SOURCES = {
    "TLDR AI": "https://tldr.tech/ai/rss",
    "TechCrunch AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "MIT Technology Review AI": "https://www.technologyreview.com/topic/artificial-intelligence/feed/",
    "The Verge AI": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "OpenAI Blog": "https://openai.com/blog/rss.xml",
    "Google AI Blog": "https://ai.googleblog.com/feeds/posts/default",
    "Hugging Face Blog": "https://huggingface.co/blog/rss.xml",
    "Anthropic Blog": "https://www.anthropic.com/news/rss",
    "NVIDIA Blog": "https://blogs.nvidia.com/blog/feed/",
}

# Configurações de performance
MAX_ARTICLES_PER_SOURCE = 8
MAX_WORKERS = 5
RSS_TIMEOUT = 15  # segundos
MAX_TOTAL_ARTICLES = 60

def clean_html(html):
    """Remove tags HTML e limpa texto"""
    if not html:
        return ""
    soup = BeautifulSoup(html, 'html.parser')
    return soup.get_text(strip=True)[:400] + "..."

def fetch_rss(source_name, url):
    """Busca notícias de um feed RSS com timeout"""
    print(f"📡 Buscando {source_name}...")

    try:
        # Configurar timeout no feedparser
        feed = feedparser.parse(url, request_headers={'User-Agent': 'TechAIBlog/1.0'})

        articles = []
        for entry in feed.entries[:MAX_ARTICLES_PER_SOURCE]:
            article = {
                "title": entry.get('title', 'Sem título'),
                "link": entry.get('link', ''),
                "published": entry.get('published', ''),
                "summary": clean_html(entry.get('summary', entry.get('description', ''))),
                "source": source_name,
                "date": datetime.now().isoformat()
            }
            articles.append(article)

        print(f"   ✅ {len(articles)} notícias de {source_name}")
        return articles

    except Exception as e:
        print(f"   ❌ Erro ao buscar {source_name}: {e}")
        return []


def fetch_all_news():
    """Busca notícias de todas as fontes em paralelo"""
    print("🔍 Iniciando coleta de notícias (paralelo)...")
    start_time = time.time()

    all_articles = []

    # Usar ThreadPoolExecutor para paralelismo
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submeter todas as tarefas
        future_to_source = {
            executor.submit(fetch_rss, source_name, url): source_name
            for source_name, url in RSS_SOURCES.items()
        }

        # Coletar resultados conforme completam
        for future in as_completed(future_to_source):
            source_name = future_to_source[future]
            try:
                articles = future.result(timeout=RSS_TIMEOUT)
                all_articles.extend(articles)
            except Exception as e:
                print(f"   ❌ Timeout/Erro em {source_name}: {e}")

    elapsed = time.time() - start_time
    print(f"⏱️  Coleta RSS concluída em {elapsed:.1f}s")

    # Ordenar por data (mais recentes primeiro)
    all_articles.sort(key=lambda x: x.get('date', ''), reverse=True)

    # Manter apenas as mais recentes
    all_articles = all_articles[:MAX_TOTAL_ARTICLES]

    # Salvar em JSON
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_articles, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Total: {len(all_articles)} notícias coletadas")
    print(f"📁 Salvo em: {DATA_FILE}")

    # Gerar resumos com Groq (com timeout menor)
    print("\n🤖 Gerando resumos com Groq...")
    import subprocess
    try:
        result = subprocess.run(
            ['python3', '/root/tech-ai-blog/scripts/summarize_with_groq.py'],
            capture_output=True,
            text=True,
            timeout=180  # 3 minutos max
        )
        print(result.stdout)
        if result.stderr:
            print(f"⚠️ Avisos: {result.stderr}")
    except subprocess.TimeoutExpired:
        print("⚠️ Timeout no Groq (180s) - continuando sem resumos")

    print("\n✅ Coleta e resumos finalizados!")

    return all_articles

if __name__ == '__main__':
    fetch_all_news()