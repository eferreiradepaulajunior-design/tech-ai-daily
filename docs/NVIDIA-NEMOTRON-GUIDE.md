# 🚀 Como Usar NVIDIA Nemotron - Guia Completo

## 📋 O que é Nemotron?

**NVIDIA Nemotron-3-Ultra-550B-A55B** é um modelo LLM massivo:
- **550B parâmetros** (um dos maiores disponíveis!)
- **Architecture:** Mixture of Experts (MoE)
- **Tags:** Agent, Frontier, Long Context, Reasoning
- **Lançado:** Abril 2026
- **Multimodal:** Texto, imagens, código

---

## 🔑 Como Obter API Key Grátis?

### Passo 1 - Acessar build.nvidia.com

```
https://build.nvidia.com
```

### Passo 2 - Procurar modelo Nemotron

```
https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b
```

### Passo 3 - Gerar API Key

1. Clique em "Prototype" → "Generate API Key"
2. Aceite os termos de uso (não suba dados confidenciais!)
3. Receba sua API key gratuita

**Formato da API Key:**
```
nvapi-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

---

## 🛠️ Como Usar a API da NVIDIA?

### Python (OpenAI SDK compatível)

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="nvapi-SUA_API_KEY_AQUI"
)

response = client.chat.completions.create(
    model="nvidia/nemotron-3-ultra-550b-a55b",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explique o que é Nemotron em português"}
    ],
    temperature=0.5,
    max_tokens=1000
)

print(response.choices[0].message.content)
```

### cURL

```bash
curl https://integrate.api.nvidia.com/v1/chat/completions \
  -H "Authorization: Bearer nvapi-SUA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "nvidia/nemotron-3-ultra-550b-a55b",
    "messages": [
      {"role": "user", "content": "Olá!"}
    ],
    "max_tokens": 100
  }'
```

### JavaScript (Fetch)

```javascript
fetch('https://integrate.api.nvidia.com/v1/chat/completions', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer nvapi-SUA_API_KEY',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    model: 'nvidia/nemotron-3-ultra-550b-a55b',
    messages: [
      { role: 'user', content: 'Olá!' }
    ],
    max_tokens: 100
  })
})
.then(response => response.json())
.then(data => console.log(data.choices[0].message.content));
```

---

## 💰 O que é Grátis vs Pago?

| Recurso | Grátis | Pago |
|---------|--------|------|
| **API Key trial** | ✅ Sim (uso limitado) | ❌ Não |
| **NIM Cloud** | ✅ Sim (endpoint gratuito) | ❌ Não |
| **Limite de tokens** | ~10K tokens/mês | Ilimitado |
| **Latência** | Normal | Alta prioridade |
| **Self-hosted** | ✅ Baixar modelo | ❌ Não |
| **SLA** | Sem garantia | 99.9% uptime |

---

## 🎯 Outros Modelos Nemotron Disponíveis

1. **nemotron-3-content-safety**
   - Multimodal (texto + imagem)
   - Detecção de conteúdo tóxico
   - LLM safety

2. **nemotron-3-ultra-550b-a55b** ⭐
   - Frontline
   - Long Context
   - Reasoning
   - **Mais poderoso**

3. **nemotron-nano** (futuro?)
   - Menor e mais rápido
   - Edge deployment

---

## 📊 Comparação com Groq

| Característica | Groq (gpt-oss-120b) | NVIDIA Nemotron (550B) |
|----------------|----------------------|------------------------|
| **Tamanho** | 120B | 550B |
| **Velocidade** | Extremamente rápida | Rápida |
| **Custo** | Grátis (com key) | Grátis (com key) |
| **Latência** | ~10ms | ~50-100ms |
| **Max tokens** | 4096 | 8192 |
| **Reasoning** | Bom | Excelente |
| **Contexto longo** | Limitado | Avançado |

---

## 🔌 Integrar no Blog Tech & AI Daily

### 1. Criar arquivo de config

```bash
/root/tech-ai-blog/data/llm-config.json
```

**Conteúdo:**
```json
{
  "groq": {
    "api_key": "gsk_SUA_KEY",
    "model": "openai/gpt-oss-120b",
    "base_url": "https://api.groq.com/openai/v1",
    "enabled": true,
    "timeout": 60000,
    "max_tokens": 150
  },
  "nvidia": {
    "api_key": "nvapi-SUA_KEY",
    "model": "nvidia/nemotron-3-ultra-550b-a55b",
    "base_url": "https://integrate.api.nvidia.com/v1",
    "enabled": false,
    "timeout": 120000,
    "max_tokens": 200
  },
  "default_provider": "groq"
}
```

### 2. Modificar app.py

```python
import json

# Carregar config
with open('data/llm-config.json') as f:
    llm_config = json.load(f)

# Escolher provider
provider = llm_config.get('default_provider', 'groq')
provider_config = llm_config[provider]

# Criar cliente
client = OpenAI(
    base_url=provider_config['base_url'],
    api_key=provider_config['api_key']
)

# Usar modelo
response = client.chat.completions.create(
    model=provider_config['model'],
    messages=[...],
    max_tokens=provider_config['max_tokens']
)
```

### 3. Alternar entre providers

```bash
# Mudar para Nemotron
python3 << 'EOF'
import json
config = json.load(open('/root/tech-ai-blog/data/llm-config.json'))
config['default_provider'] = 'nvidia'
config['nvidia']['enabled'] = True
json.dump(config, open('/root/tech-ai-blog/data/llm-config.json', 'w'), indent=2)
EOF

# Reiniciar servidor
pkill -f "python3 app.py"
cd /root/tech-ai-blog && python3 app.py &
```

---

## 📈 Quando Usar Cada Provider?

### Use **Groq** para:
- Resumos rápidos
- Chat em tempo real
- Latência crítica
- Grande volume de tokens

### Use **Nemotron** para:
- Reasoning complexo
- Contexto longo
- Queries especializadas
- Precisão de ponta
- Multi-turno profundo

---

## ⚠️ Limitações Grátis

**NVIDIA Trial:**
- ~10K tokens/mês
- Sem garantia de disponibilidade
- Logs de uso são monitorados
- Não suba dados confidenciais!

**Groq Free Tier:**
- 1M tokens gratuitos
- 200 req/min limit
- Rate limits

---

## 🚀 Teste Agora!

```python
from openai import OpenAI

# Substitua pela sua key
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="nvapi-XXXXXXX"
)

response = client.chat.completions.create(
    model="nvidia/nemotron-3-ultra-550b-a55b",
    messages=[
        {"role": "user", "content": "Explique IA em português, em 3 linhas"}
    ],
    max_tokens=200
)

print(response.choices[0].message.content)
```

---

**Quer que eu integre o Nemotron no blog agora?** 🚀