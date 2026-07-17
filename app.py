#!/usr/bin/env python3
"""
Backend Flask - Tech & AI Daily
Autor: Edson Ferreira
Data: 2026-07-12
"""

from flask import Flask, jsonify, send_from_directory, request, redirect, url_for, session, render_template_string, render_template
from flask_cors import CORS
from functools import wraps
import json
import os
from datetime import datetime
import subprocess
import sys
import uuid
import hashlib

# Adicionar scripts ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))
from chat_cache import get_cached_response, save_response, get_similar_responses, init_db
from summarize_with_llm import chat_completion

app = Flask(__name__)
app.secret_key = os.environ.get('PIPELINE_SECRET_KEY', 'pipeline-dev-key-change-in-production')
app.config['SESSION_COOKIE_SECURE'] = True  # HTTPS only
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_PATH'] = '/'
CORS(app)

# Configuração de autenticação
PIPELINE_USERNAME = os.environ.get('PIPELINE_USERNAME', 'admin')
PIPELINE_PASSWORD_HASH = os.environ.get('PIPELINE_PASSWORD_HASH', hashlib.sha256('admin123'.encode()).hexdigest())

# Decorador de autenticação
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('pipeline_authenticated'):
            return redirect(url_for('pipeline_login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def verify_password(password):
    """Verifica senha contra hash SHA256"""
    return hashlib.sha256(password.encode()).hexdigest() == PIPELINE_PASSWORD_HASH

# Configurações
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
DATA_FILE = os.path.join(DATA_DIR, 'news.json')
SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), 'scripts')

# Garantir diretórios
os.makedirs(DATA_DIR, exist_ok=True)

# Inicializar cache
init_db()

# ==================== PIPELINE TASKS API ====================

TASKS_FILE = os.path.join(DATA_DIR, 'tasks.json')

def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    with open(TASKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

# Inicializar arquivo de tasks se não existir
if not os.path.exists(TASKS_FILE):
    save_tasks([])

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Lista todas as tarefas"""
    tasks = load_tasks()
    return jsonify({'tasks': tasks})

@app.route('/api/tasks', methods=['POST'])
def create_task():
    """Cria uma nova tarefa"""
    data = request.json
    if not data or not data.get('title'):
        return jsonify({'error': 'Título é obrigatório'}), 400
    
    task = {
        'id': str(uuid.uuid4())[:8],
        'title': data['title'],
        'column': data.get('column', 'ideias'),
        'category': data.get('category', ''),
        'description': data.get('description', ''),
        'createdAt': datetime.now().isoformat(),
        'updatedAt': datetime.now().isoformat()
    }
    
    tasks = load_tasks()
    tasks.append(task)
    save_tasks(tasks)
    return jsonify({'task': task}), 201

@app.route('/api/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    """Atualiza uma tarefa"""
    data = request.json
    tasks = load_tasks()
    
    for i, task in enumerate(tasks):
        if task['id'] == task_id:
            tasks[i].update(data)
            tasks[i]['updatedAt'] = datetime.now().isoformat()
            save_tasks(tasks)
            return jsonify({'task': tasks[i]})
    
    return jsonify({'error': 'Tarefa não encontrada'}), 404

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Exclui uma tarefa"""
    tasks = load_tasks()
    tasks = [t for t in tasks if t['id'] != task_id]
    save_tasks(tasks)
    return jsonify({'success': True})

# ========================================================
# ROTAS EXISTENTES
# ========================================================

@app.route('/')
def index():
    """Página principal"""
    return send_from_directory('templates', 'index.html')

@app.route('/case-study')
@app.route('/case-study/hermes')
def case_study():
    """Case Study: Hermes Agent + Tech & AI Daily"""
    return send_from_directory('templates', 'case-study-hermes.html')

@login_required
@app.route('/pipeline')
def pipeline():
    """Pipeline Visual - Protegido por autenticação"""
    import logging
    logging.warning(f"PIPELINE ACCESS: session={dict(session)}")
    return render_template('pipeline.html')

# ==================== ROTAS DE AUTENTICAÇÃO ====================

@app.route('/pipeline/login', methods=['GET', 'POST'])
def pipeline_login():
    """Login para acessar o pipeline"""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        if username == PIPELINE_USERNAME and verify_password(password):
            session['pipeline_authenticated'] = True
            session['pipeline_user'] = username
            next_url = request.args.get('next') or url_for('pipeline')
            return redirect(next_url)
        
        return render_template_string(LOGIN_TEMPLATE, error='Credenciais inválidas')
    
    # Se já logado, redirecionar
    if session.get('pipeline_authenticated'):
        return redirect(url_for('pipeline'))
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/pipeline/logout')
def pipeline_logout():
    """Logout do pipeline"""
    session.clear()
    return redirect(url_for('pipeline_login'))

# Template de login inline
LOGIN_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pipeline - Login</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0a0f1a;
            --card: #111827;
            --border: #1f2937;
            --fg: #f1f5f9;
            --fg-muted: #64748b;
            --accent: #00d4aa;
            --accent-glow: rgba(0, 212, 170, 0.2);
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Inter', sans-serif;
            background: var(--bg);
            color: var(--fg);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        body::before {
            content: '';
            position: fixed;
            inset: 0;
            background: radial-gradient(ellipse at center, #00d4aa11 0%, transparent 70%);
            pointer-events: none;
        }
        .login-card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 2.5rem;
            width: 100%;
            max-width: 400px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
            position: relative;
            z-index: 1;
        }
        .logo {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.75rem;
            margin-bottom: 2rem;
        }
        .logo-icon {
            width: 48px;
            height: 48px;
            background: linear-gradient(135deg, var(--accent), #a855f7);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            color: #0a0f1a;
        }
        .logo-text {
            font-size: 1.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, var(--fg), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        h1 {
            text-align: center;
            margin-bottom: 0.5rem;
            font-size: 1.5rem;
        }
        .subtitle {
            text-align: center;
            color: var(--fg-muted);
            margin-bottom: 2rem;
            font-size: 0.9rem;
        }
        .form-group { margin-bottom: 1.25rem; }
        label {
            display: block;
            margin-bottom: 0.5rem;
            font-size: 0.875rem;
            font-weight: 500;
            color: var(--fg);
        }
        input {
            width: 100%;
            padding: 0.875rem 1rem;
            background: var(--bg);
            border: 1px solid var(--border);
            border-radius: 10px;
            color: var(--fg);
            font-size: 1rem;
            font-family: inherit;
            transition: all 0.2s;
        }
        input:focus {
            outline: none;
            border-color: var(--accent);
            box-shadow: 0 0 0 3px var(--accent-glow);
        }
        input::placeholder { color: var(--fg-muted); }
        .error {
            background: rgba(239, 68, 68, 0.15);
            border: 1px solid rgba(239, 68, 68, 0.3);
            color: #fca5a5;
            padding: 0.875rem 1rem;
            border-radius: 10px;
            margin-bottom: 1.25rem;
            font-size: 0.875rem;
            text-align: center;
        }
        .btn-submit {
            width: 100%;
            padding: 1rem;
            background: linear-gradient(135deg, var(--accent), #00b894);
            color: var(--bg);
            border: none;
            border-radius: 10px;
            font-size: 1rem;
            font-weight: 600;
            font-family: inherit;
            cursor: pointer;
            transition: all 0.2s;
        }
        .btn-submit:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 30px rgba(0, 212, 170, 0.4);
        }
        .footer {
            margin-top: 1.5rem;
            text-align: center;
            color: var(--fg-muted);
            font-size: 0.75rem;
        }
    </style>
</head>
<body>
    <div class="login-card">
        <div class="logo">
            <div class="logo-icon"><i class="fas fa-diagram-project"></i></div>
            <span class="logo-text">Pipeline</span>
        </div>
        <h1>Central de Comando</h1>
        <p class="subtitle">Digite suas credenciais para acessar</p>
        
        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}
        
        <form method="POST">
            <div class="form-group">
                <label for="username">Usuário</label>
                <input type="text" id="username" name="username" placeholder="admin" required autocomplete="username">
            </div>
            <div class="form-group">
                <label for="password">Senha</label>
                <input type="password" id="password" name="password" placeholder="••••••••" required autocomplete="current-password">
            </div>
            <button type="submit" class="btn-submit">Entrar</button>
        </form>
        
        <div class="footer">
            Pipeline Visual • Tech & AI Daily
        </div>
    </div>
</body>
</html>
'''

@app.route('/api/news')
def get_news():
    """Retorna todas as notícias"""
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                news = json.load(f)
            return jsonify(news)
        else:
            return jsonify([])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/refresh', methods=['POST'])
def refresh_news():
    """Força atualização das notícias"""
    try:
        script_path = os.path.join(SCRIPTS_DIR, 'fetch_news.py')
        result = subprocess.run(['python3', script_path], capture_output=True, text=True, timeout=300)

        if result.returncode == 0:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                news = json.load(f)
            return jsonify({
                'success': True,
                'message': 'Notícias atualizadas com sucesso',
                'count': len(news)
            })
        else:
            return jsonify({
                'success': False,
                'error': result.stderr
            }), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat_with_news():
    """Chat com IA sobre notícia específica - com cache inteligente"""
    try:
        from groq import Groq
        from chat_cache import get_cached_response, save_response, get_similar_responses

        data = request.json
        message = data.get('message', '')
        article = data.get('article', {})

        if not message:
            return jsonify({'error': 'Mensagem não fornecida'}), 400

        if not article:
            return jsonify({'error': 'Artigo não fornecido'}), 400

        article_title = article.get('title', '')
        article_source = article.get('source', '')

        # 1. Tentar buscar no cache (busca exata)
        cached_response = get_cached_response(article_title, message)

        if cached_response:
            print(f"✅ CACHE HIT - Economizando tokens!")
            return jsonify({
                'response': cached_response,
                'article_title': article_title,
                'from_cache': True,
                'similar_questions': []
            })

        # 2. Se não achou, chamar LLM (Nemotron ou Groq)
        print(f"🆕 CACHE MISS - Chamando LLM...")

        # Criar contexto da notícia
        context = f"""TÍTULO: {article.get('title', '')}
FONTE: {article.get('source', '')}
LINK: {article.get('link', '')}
RESUMO ORIGINAL: {article.get('summary', '')}
RESUMO IA: {article.get('ai_summary', '')}"""

        # System prompt
        system_prompt = """Você é um assistente brasileiro especializado em explicar notícias de tecnologia e IA.

REGRAS IMPORTANTES:
1. SEMPRE responda em PORTUGUÊS DO BRASIL
2. Use a notícia fornecida como contexto principal
3. Explique de forma clara e didática
4. Seja direto e conciso
5. Se não souber a resposta baseado na notícia, seja honesto
6. Adapte a resposta ao nível de conhecimento do usuário
7. Use exemplos práticos quando possível
8. Mantenha um tom amigável e educativo
9. Use formatação Markdown (títulos, listas, tabelas, etc.)

Contexto da notícia será fornecido a cada mensagem."""

        # Messages array
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"""CONTEXTO DA NOTÍCIA:
{context}

PERGUNTA DO USUÁRIO: {message}

Responda em PORTUGUÊS DO BRASIL."""
            }
        ]

        # Usar chat_completion (Nemotron ou Groq)
        llm_response = chat_completion(messages)
        response = llm_response.get('content', '')
        provider = llm_response.get('provider', 'unknown')
        model = llm_response.get('model', 'unknown')

        print(f"🤖 Resposta de {provider} ({model})")

        # 3. Salvar no cache
        save_response(article_title, article_source, message, response)

        # 4. Buscar perguntas similares para sugerir
        similar = get_similar_responses(article_title, message)

        return jsonify({
            'response': response,
            'article_title': article_title,
            'from_cache': False,
            'similar_questions': similar[:3]  # Top 3 similares
        })

    except Exception as e:
        print(f"❌ Erro no chat: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'news_file_exists': os.path.exists(DATA_FILE)
    })

@app.route('/api/cache/stats')
def cache_stats():
    """Estatísticas do cache de chat"""
    try:
        from chat_cache import get_cache_stats
        stats = get_cache_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Tech & AI Daily Backend")
    print("📡 Rodando em http://0.0.0.0:5001")
    app.run(host='0.0.0.0', port=5001, debug=True)