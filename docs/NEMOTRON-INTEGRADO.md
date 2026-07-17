# 🎉 NVIDIA Nemotron Integrado ao Blog!

## ✅ O que foi feito?

1. **API Key configurada**
   - Nemotron API key adicionada em `/root/tech-ai-blog/data/llm-config.json`
   - Configuração carrega automaticamente em `summarize_with_llm.py`

2. **Sistema multi-provider**
   - Suporta **Groq** (gpt-oss-120b) e **NVIDIA** (nemotron-3-ultra-550b-a55b)
   - Provider padrão: **NVIDIA Nemotron** 🚀

3. **Backend atualizado**
   - `app.py` usa `chat_completion()` ao invés de Groq direto
   - Cache SQLite continua economizando tokens

4. **Teste bem-sucedido**
   ```bash
   curl https://hermes.waluthmkt.com.br/blog/api/health
   # ✅ Status: healthy

   curl -X POST https://hermes.waluthmkt.com.br/blog/api/chat \
     -d '{"message": "O que é IA generativa?", ...}'
   # ✅ Resposta formatada em Markdown!
   ```

---

## 📊 Comparação de Resposta

| Característica | Groq | NVIDIA Nemotron |
|----------------|------|------------------|
| **Velocidade** | Ultra rápida | Rápida |
| **Formato** | Básico | **Markdown rico** (tabelas, emojis, headers) |
| **Profundidade** | Básica | **Didática** (comparativos, exemplos) |
| **Tokens** | 1000 max | 200 max (configurável) |
| **Reasoning** | Padrão | **Thinking Mode** (enable_thinking) |

---

## 🔄 Como Alternar Entre Providers?

### Método 1: Editar config.json

```bash
# Editar arquivo de config
nano /root/tech-ai-blog/data/llm-config.json

# Mudar default_provider
{
  "default_provider": "nvidia"  # ou "groq"
}

# Reiniciar Gunicorn
pkill -f "gunicorn.*app:app"
cd /root/tech-ai-blog && /usr/local/lib/hermes-agent/venv/bin/gunicorn \
  --workers 4 --bind 0.0.0.0:5001 app:app &
```

### Método 2: Script rápido

```bash
# Alternar para NVIDIA
python3 << 'EOF'
import json
config = json.load(open('/root/tech-ai-blog/data/llm-config.json'))
config['default_provider'] = 'nvidia'
json.dump(config, open('/root/tech-ai-blog/data/llm-config.json', 'w'), indent=2)
print("✅ Provider mudado para NVIDIA Nemotron")
EOF

# Alternar para Groq
python3 << 'EOF'
import json
config = json.load(open('/root/tech-ai-blog/data/llm-config.json'))
config['default_provider'] = 'groq'
json.dump(config, open('/root/tech-ai-blog/data/llm-config.json', 'w'), indent=2)
print("✅ Provider mudado para Groq")
EOF

# Reiniciar servidor
pkill -f "gunicorn.*app:app" && \
cd /root/tech-ai-blog && \
/usr/local/lib/hermes-agent/venv/bin/gunicorn \
  --workers 4 --bind 0.0.0.0:5001 app:app &
```

### Método 3: Via API endpoint (futuro)

Você pode adicionar endpoint para troca dinâmica:

```python
@app.route('/api/provider/switch', methods=['POST'])
def switch_provider():
    provider = request.json.get('provider')
    config_path = '/root/tech-ai-blog/data/llm-config.json'

    with open(config_path) as f:
        config = json.load(f)

    config['default_provider'] = provider

    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)

    return jsonify({'success': True, 'provider': provider})
```

---

## 🧠 Feature: Thinking Mode (NVIDIA Exclusive)

O Nemotron suporta **"Thinking Mode"** - mostra o raciocínio interno!

```python
# Ativar em llm-config.json
{
  "nvidia": {
    "thinking_mode": true  # <-- ATIVAR
  }
}
```

**Como funciona:**
```python
completion = client.chat.completions.create(
  model="nvidia/nemotron-3-ultra-550b-a55b",
  messages=[...],
  extra_body={
    "chat_template_kwargs": {"enable_thinking": True},
    "reasoning_budget": 16384
  },
  stream=True
)

# Capturar raciocínio separado da resposta
for chunk in completion:
  reasoning = getattr(chunk.choices[0].delta, "reasoning_content", None)
  if reasoning:
    print("🧠 PENSAMENTO:", reasoning)
  if chunk.choices[0].delta.content:
    print("💬 RESPOSTA:", chunk.choices[0].delta.content)
```

**Quando usar Thinking Mode:**
- ✅ Queries complexas (reasoning pesado)
- ✅ Debug de código
- ✅ Análise profundas
- ❌ Queries rápidas (sobrecarga)

---

## 💰 Custos e Limites

### NVIDIA Nemotron (Free Trial)
- ✅ **Gratis** com API key
- ~10K tokens/mês
- Rate limit desconhecido
- Logs monitorados (não suba dados sensíveis!)

### Groq (Free Tier)
- ✅ **1M tokens** gratuitos
- 200 req/min
- Rate limit mais claro
- Menos restritivo

**Recomendação:**
- Use **Nemotron** para **qualidade e didática** (chat do blog)
- Use **Groq** para **volume e velocidade** (resumos massivos)

---

## 📈 Como Monitorar Uso?

### Ver logs do Gunicorn

```bash
# Access log
tail -f /var/log/gunicorn-tech-ai.log

# Error log
tail -f /var/log/gunicorn-tech-ai-error.log
```

### Ver estatísticas do cache

```bash
curl https://hermes.waluthmkt.com.br/blog/api/cache/stats | python3 -m json.tool
```

**Resposta:**
```json
{
  "total_responses": 42,
  "cache_hits": 15,
  "cache_misses": 27,
  "hit_rate": 0.357,
  "tokens_saved": 15000
}
```

---

## 🧪 Testar Localmente

```bash
# Teste simples
cd /root/tech-ai-blog
python3 scripts/summarize_with_llm.py

# Teste chat
curl -X POST http://localhost:5001/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "O que é AI generativa?",
    "article": {
      "title": "AI Generativa",
      "source": "TechCrunch",
      "summary": "AI generativa",
      "ai_summary": "AI gen"
    }
  }' | python3 -m json.tool
```

---

## 🎯 Quando Usar Cada Provider?

| Caso de uso | Provider | Por quê? |
|-------------|----------|---------|
| **Chat contextual** | NVIDIA Nemotron | Didática, Markdown rico |
| **Resumos rápidos** | Groq | Velocidade extrema |
| **Reasoning complexo** | NVIDIA Nemotron | Thinking Mode |
| **Alto volume** | Groq | 1M tokens grátis |
| **Explicações detalhadas** | NVIDIA Nemotron | 550B params, mais contexto |
| **Queries simples** | Groq | Menor latência |

---

## 📚 Documentação Adicional

- Guia completo: `/root/tech-ai-blog/docs/NVIDIA-NEMOTRON-GUIDE.md`
- Configuração: `/root/tech-ai-blog/data/llm-config.json`
- Scripts: `/root/tech-ai-blog/scripts/summarize_with_llm.py`

---

**🎉 Integração concluída! Seu blog agora usa o poderoso NVIDIA Nemotron!**

**Quer que eu adicione interface para trocar provider dinamicamente no frontend?** 🚀