# 🚀 Tech & AI Daily — Blog Automatizado de IA

> **Blog diário de notícias de IA e tecnologia** — Atualizado automaticamente às 8h UTC-3 via cronjob, com resumos gerados por IA (Groq) e cache inteligente de chat.

---

## 🌐 Demo Online

**https://hermes.waluthmkt.com.br/blog**

---

## ✨ Funcionalidades

| Feature | Descrição |
|---------|-----------|
| **Coleta RSS Automática** | 6 fontes (TLDR AI, TechCrunch, MIT Tech Review, The Verge, AI News, OpenAI Blog) |
| **Resumos IA** | Groq `openai/gpt-oss-120b` — 120 chars em PT-BR |
| **Cache Inteligente** | SQLite + busca fuzzy (30% similaridade) — economiza ~50% tokens |
| **Chat com Notícias** | Pergunte sobre qualquer artigo — resposta contextual com cache |
| **Atualização Diária** | Cronjob às 8h UTC-3 (11h UTC) |
| **Design Responsivo** | Tailwind + Inter + Chart.js + Chart de distribuição |

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                        NGINX (SSL)                              │
│  hermes.waluthmkt.com.br/blog  →  proxy_pass localhost:5001    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FLASK APP (Gunicorn 4 workers)               │
│  /api/news        → Lista notícias (JSON)                       │
│  /api/refresh     → Força coleta RSS + resumos IA               │
│  /api/chat        → Chat com cache inteligente                  │
│  /api/cache/stats → Estatísticas do cache                       │
│  /api/health      → Health check                                │
└─────────────────────────────────────────────────────────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              ▼                 ▼                 ▼
        ┌─────────┐      ┌─────────────┐   ┌─────────────┐
        │ SQLite  │      │  GROQ API   │   │  RSS Feeds  │
        │ news.json│      │ Resumos IA  │   │ 6 fontes    │
        │ chat_cache│      │ gpt-oss-120b│   │ (XML/Atom)  │
        └─────────┘      └─────────────┘   └─────────────┘
```

---

## 🚀 Quick Start

### 1. Clone e entre
```bash
git clone https://github.com/eferreiradepaulajunior-design/tech-ai-daily.git
cd tech-ai-daily
```

### 2. Configure variáveis
```bash
cp .env.example .env
# Edite .env com suas chaves:
# GROQ_API_KEY=sua_chave_groq
# PIPELINE_SECRET_KEY=sua_chave_secreta
# PIPELINE_USERNAME=admin
# PIPELINE_PASSWORD_HASH=seu_hash_sha256
```

### 3. Instale dependências
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Inicialize banco e rode
```bash
python3 -c "from scripts.chat_cache import init_db; init_db()"
python3 app.py
# Roda em http://localhost:5001
```

### 4. Produção (Gunicorn + Systemd)
```bash
# Configurar systemd service (ver tech-ai-daily.service)
sudo systemctl enable tech-ai-daily
sudo systemctl start tech-ai-daily
```

---

## 📦 Dependências Principais

| Pacote | Versão | Uso |
|--------|--------|-----|
| Flask | 3.x | Web framework |
| Gunicorn | 21.x | WSGI server |
| feedparser | 6.x | RSS parsing |
| groq | 0.x | IA resumos |
| gunicorn | 21.x | Produção |
| apscheduler | 3.x | Cron interno (opcional) |

---

## 🔧 Configuração (.env)

```bash
# Groq API
GROQ_API_KEY=gsk_xxx...

# Auth Pipeline
PIPELINE_SECRET_KEY=sua_chave_super_secreta_aqui
PIPELINE_USERNAME=admin
PIPELINE_PASSWORD_HASH=sha256_da_senha

# Opcional
GROQ_MODEL=openai/gpt-oss-120b
MAX_SUMMARY_CHARS=120
```

---

## 📡 Endpoints API

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/news` | Lista todas as notícias |
| POST | `/api/refresh` | Força atualização (coleta + IA) |
| POST | `/api/chat` | Chat com artigo (cache) |
| GET | `/api/cache/stats` | Stats do cache |
| GET | `/api/health` | Health check |

---

## ⏰ Cronjob (Atualização Diária)

**Horário:** 8h UTC-3 (11h UTC)  
**Comando:** `python3 scripts/cron_update.py`

```bash
# Via cronjob Hermes (já configurado)
cronjob action=list
# Job: 169f781b20c2 — "tech-ai-daily-update" — 0 11 * * *
```

---

## 📊 Fontes RSS

| Fonte | URL | Categoria |
|-------|-----|-----------|
| TLDR AI | `https://tldr.tech/ai/rss` | Newsletter diária |
| TechCrunch AI | `https://techcrunch.com/category/artificial-intelligence/feed/` | Notícias |
| MIT Tech Review | `https://www.technologyreview.com/topic/artificial-intelligence/feed/` | Acadêmico/Técnico |
| The Verge AI | `https://www.theverge.com/rss/ai-artificial-intelligence/index.xml` | Tech |
| AI News | `https://artificialintelligence-news.com/feed/` | Especializado |
| OpenAI Blog | `https://openai.com/blog/rss.xml` | Oficial |

---

## 💾 Cache de Chat (SQLite)

**Arquivo:** `data/chat_cache.db`

| Feature | Detalhe |
|---------|---------|
| **Busca exata** | MD5(pergunta + artigo) |
| **Busca fuzzy** | 30% similaridade (Levenshtein) |
| **Contador** | Incrementa a cada uso |
| **Economia** | ~50% tokens em produção |

---

## 🎨 Frontend (Templates)

| Template | Descrição |
|----------|-----------|
| `index.html` | Blog principal (grid, filtros, busca, chat modal) |
| `case-study-hermes.html` | Case study Hermes + Tech & AI Daily |
| `pipeline.html` | Dashboard Kanban (protegido por auth) |

---

## 🔐 Autenticação Pipeline

- **Login:** `/pipeline/login`
- **Dashboard:** `/pipeline` (Kanban 5 colunas)
- **Auth:** Session cookie (HttpOnly, Secure, SameSite=Lax)
- **Hash:** SHA-256 da senha

---

## 📈 Métricas / Health

```bash
# Health check
curl http://localhost:5001/api/health

# Stats cache
curl http://localhost:5001/api/cache/stats

# Forçar refresh
curl -X POST http://localhost:5001/api/refresh
```

---

## 🛠️ Manutenção

```bash
# Logs
tail -f /var/log/tech-ai-daily.log

# Reiniciar serviço
sudo systemctl restart tech-ai-daily

# Forçar coleta manual
cd /root/tech-ai-blog
python3 scripts/fetch_news.py

# Ver logs Nginx
tail -f /var/log/nginx/access.log
```

---

## 📁 Estrutura de Pastas

```
tech-ai-daily/
├── app.py                      # Flask app principal
├── requirements.txt
├── .env.example
├── start.sh / start_gunicorn.sh
├── data/
│   ├── news.json               # Notícias cacheadas
│   ├── chat_cache.db           # SQLite chat cache
│   └── llm-config.json         # Config Groq
├── scripts/
│   ├── fetch_news.py           # Coleta RSS + IA
│   ├── summarize_with_groq.py  # Resumos IA
│   ├── cron_update.py          # Cronjob entry point
│   ├── chat_cache.py           # Cache SQLite
│   └── summarize_with_llm.py   # LLM wrapper
├── templates/
│   ├── index.html
│   ├── case-study-hermes.html
│   └── pipeline.html
└── static/                     # CSS/JS (se houver)
```

---

## 🚀 Deploy (Resumo)

| Componente | Comando |
|------------|---------|
| **SSL/HTTPS** | Certbot (Let's Encrypt) já configurado |
| **Nginx** | Proxy reverso → localhost:5001 |
| **Systemd** | `tech-ai-daily.service` (Gunicorn 4 workers) |
| **Cron** | Hermes cronjob `169f781b20c2` (diário 11h UTC) |
| **Logs** | `/var/log/tech-ai-daily.log` + journald |

---

## 📝 Licença

MIT — Use livremente.

---

## 🤝 Contribuição

1. Fork
2. Branch: `git checkout -b feature/nova-fonte`
3. Commit: `git commit -m "feat: adiciona fonte RSS X"`
4. Push: `git push origin feature/nova-fonte`
5. PR aberto

---

## 📞 Contato

**Edson Ferreira** — edsonjr182@gmail.com  
**Empresa:** PraxisIs  
**Blog:** https://hermes.waluthmkt.com.br/blog