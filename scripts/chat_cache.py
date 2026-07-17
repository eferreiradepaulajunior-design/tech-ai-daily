#!/usr/bin/env python3
"""
Sistema de Cache de Chat - SQLite
Autor: Edson Ferreira
Data: 2026-07-12
"""

import sqlite3
import json
import os
from datetime import datetime
import hashlib

DB_FILE = "/root/tech-ai-blog/data/chat_cache.db"

def init_db():
    """Inicializa banco de dados do cache"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_title TEXT NOT NULL,
            article_source TEXT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            question_hash TEXT UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            used_count INTEGER DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_article_title ON chat_cache(article_title)
    ''')

    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_question_hash ON chat_cache(question_hash)
    ''')

    conn.commit()
    conn.close()

def get_question_hash(article_title, question):
    """Gera hash único da pergunta + artigo"""
    combined = f"{article_title.lower().strip()}:{question.lower().strip()}"
    return hashlib.md5(combined.encode()).hexdigest()

def save_response(article_title, article_source, question, answer):
    """Salva resposta no cache"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    question_hash = get_question_hash(article_title, question)

    try:
        cursor.execute('''
            INSERT INTO chat_cache (article_title, article_source, question, answer, question_hash)
            VALUES (?, ?, ?, ?, ?)
        ''', (article_title, article_source, question, answer, question_hash))

        conn.commit()
        print(f"✅ Resposta salva no cache: {question[:50]}...")
        return True
    except sqlite3.IntegrityError:
        # Já existe, atualizar contador de uso
        cursor.execute('''
            UPDATE chat_cache
            SET used_count = used_count + 1
            WHERE question_hash = ?
        ''', (question_hash,))
        conn.commit()
        print(f"🔄 Resposta já existe, contador atualizado")
        return False
    finally:
        conn.close()

def get_cached_response(article_title, question):
    """Busca resposta em cache (exata)"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    question_hash = get_question_hash(article_title, question)

    cursor.execute('''
        SELECT answer, used_count, created_at
        FROM chat_cache
        WHERE question_hash = ?
        LIMIT 1
    ''', (question_hash,))

    result = cursor.fetchone()
    conn.close()

    if result:
        answer, used_count, created_at = result

        # Atualizar contador
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE chat_cache
            SET used_count = used_count + 1
            WHERE question_hash = ?
        ''', (question_hash,))
        conn.commit()
        conn.close()

        print(f"✅ Cache HIT: Resposta encontrada (usada {used_count + 1}x)")
        return answer
    else:
        print(f"❌ Cache MISS: Resposta não encontrada")
        return None

def get_similar_responses(article_title, question, limit=3):
    """Busca respostas similares (búsqueda fuzzy)"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Buscar por palavras-chave da pergunta
    question_words = question.lower().split()

    cursor.execute('''
        SELECT question, answer, used_count
        FROM chat_cache
        WHERE article_title = ?
        ORDER BY used_count DESC
        LIMIT ?
    ''', (article_title, limit * 3))

    results = cursor.fetchall()
    conn.close()

    # Calcular similaridade simples (overlap de palavras)
    similar_responses = []
    for cached_question, answer, used_count in results:
        cached_words = set(cached_question.lower().split())
        question_words_set = set(question_words)

        overlap = len(cached_words & question_words_set)
        total = len(cached_words | question_words_set)

        if total > 0:
            similarity = overlap / total
            if similarity > 0.3:  # 30% de similaridade
                similar_responses.append({
                    'question': cached_question,
                    'answer': answer,
                    'similarity': similarity,
                    'used_count': used_count
                })

    # Ordenar por similaridade
    similar_responses.sort(key=lambda x: x['similarity'], reverse=True)

    return similar_responses[:limit]

def get_cache_stats():
    """Estatísticas do cache"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM chat_cache')
    total = cursor.fetchone()[0]

    cursor.execute('SELECT SUM(used_count) FROM chat_cache')
    total_uses = cursor.fetchone()[0] or 0

    cursor.execute('SELECT AVG(used_count) FROM chat_cache')
    avg_uses = cursor.fetchone()[0] or 0

    cursor.execute('SELECT question, used_count FROM chat_cache ORDER BY used_count DESC LIMIT 5')
    top_questions = cursor.fetchall()

    conn.close()

    return {
        'total_responses': total,
        'total_uses': total_uses,
        'avg_uses': round(avg_uses, 2),
        'top_questions': top_questions
    }

if __name__ == '__main__':
    init_db()
    print("✅ Cache inicializado")
    print(f"📊 Estatísticas: {get_cache_stats()}")