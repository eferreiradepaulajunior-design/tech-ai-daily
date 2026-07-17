#!/usr/bin/env python3
"""
Summarizer with NVIDIA Nemotron or Groq
Supports both providers with thinking mode for NVIDIA
"""
import json
import os
from openai import OpenAI

# Carregar config
config_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'llm-config.json')
with open(config_path) as f:
    config = json.load(f)

# Provider padrão
provider = config.get('default_provider', 'groq')
provider_config = config[provider]

print(f"🤖 Usando {provider.upper()}: {provider_config['model']}")

client = OpenAI(
    base_url=provider_config['base_url'],
    api_key=provider_config['api_key']
)

def summarize_text(text, max_tokens=120):
    """Summarize text using selected provider"""

    system_prompt = "Resuma o texto abaixo em português, máximo 120 caracteres."

    if provider == 'nvidia' and provider_config.get('thinking_mode', False):
        # NVIDIA com thinking mode
        completion = client.chat.completions.create(
            model=provider_config['model'],
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=1,
            top_p=0.95,
            max_tokens=provider_config['max_tokens'],
            extra_body={
                "chat_template_kwargs": {"enable_thinking": True},
                "reasoning_budget": provider_config['max_tokens']
            },
            stream=False
        )
        return completion.choices[0].message.content
    else:
        # Groq ou NVIDIA sem thinking mode
        completion = client.chat.completions.create(
            model=provider_config['model'],
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0.7,
            max_tokens=provider_config['max_tokens'],
            stream=False
        )
        return completion.choices[0].message.content

def chat_completion(messages, system_prompt=None):
    """Chat completion for /api/chat endpoint"""

    if system_prompt:
        messages = [{"role": "system", "content": system_prompt}] + messages

    if provider == 'nvidia' and provider_config.get('thinking_mode', False):
        # NVIDIA com thinking mode
        completion = client.chat.completions.create(
            model=provider_config['model'],
            messages=messages,
            temperature=1,
            top_p=0.95,
            max_tokens=provider_config['max_tokens'],
            extra_body={
                "chat_template_kwargs": {"enable_thinking": True},
                "reasoning_budget": provider_config['max_tokens']
            },
            stream=False
        )
        return {
            "content": completion.choices[0].message.content,
            "provider": "nvidia",
            "model": provider_config['model']
        }
    else:
        # Groq ou NVIDIA sem thinking mode
        completion = client.chat.completions.create(
            model=provider_config['model'],
            messages=messages,
            temperature=0.7,
            max_tokens=provider_config['max_tokens'],
            stream=False
        )
        return {
            "content": completion.choices[0].message.content,
            "provider": provider,
            "model": provider_config['model']
        }

if __name__ == '__main__':
    # Teste
    test_text = """
    A IA generativa está transformando a indústria de tecnologia. Modelos como GPT,
    Claude e Gemini permitem criar conteúdo, código e assistentes virtuais.
    As empresas estão adotando essas tecnologias para melhorar produtividade.
    """

    print("\n📝 Texto original:")
    print(test_text)

    print("\n✂️  Resumo:")
    summary = summarize_text(test_text)
    print(summary)

    print(f"\n📊 Tamanho do resumo: {len(summary)} caracteres")