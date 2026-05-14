"""Agent 1 — Content Strategist
Gera o calendário editorial mensal estruturado em JSON.
Usa claude-opus-4-7 com cache no system prompt.
"""

from __future__ import annotations

import json
import re

import anthropic

from models import ContentCalendar, InputStrategist

SYSTEM_PROMPT = """Você é um estrategista de conteúdo especializado em marcas wellness brasileiras.

Sua tarefa é planejar o calendário mensal de Instagram para uma marca de kombucha premium
voltada a adultos de 30 a 50 anos interessados em saúde, energia e qualidade de vida.

DIRETRIZES OBRIGATÓRIAS:
- Aplicar a regra 70/20/10 na distribuição de conteúdo:
  * 70% categoria "valor": benefícios, hábitos wellness, educação, saúde intestinal
  * 20% categoria "branding": bastidores, processo artesanal, lifestyle saudável
  * 10% categoria "venda": promoções, kits, lançamentos, CTA para direct/WhatsApp
- 4 posts de feed por semana, 3 reels por semana (stories são definidos por tema)
- Tom: leve, sofisticado, inspirador e educativo
- NUNCA usar linguagem médica, promessas milagrosas ou comunicação infantilizada
- Cada semana deve ter um tema central e pelo menos 2 hooks de destaque
- Considerar as datas sazonais fornecidas no input

PILARES DISPONÍVEIS (use todos ao longo do mês):
1. Saúde Intestinal
2. Energia Natural
3. Lifestyle Wellness
4. Educação sobre Kombucha
5. Social Proof
6. Produto

TIPOS DE CTA:
- "relacionamento": engajamento e comentários
- "compartilhamento": amplificação orgânica
- "venda": conversão via direct ou WhatsApp

FORMATO DE SAÍDA — retorne SOMENTE JSON válido, sem nenhum texto adicional:
{
  "mes": "string",
  "semanas": [
    {
      "semana": 1,
      "tema_central": "string",
      "posts": [
        {
          "dia": "string (ex: Segunda, Terça...)",
          "tipo": "feed" | "reel" | "story",
          "pilar": "string",
          "categoria": "valor" | "branding" | "venda",
          "hook": "string (frase impactante)",
          "cta": "relacionamento" | "compartilhamento" | "venda"
        }
      ]
    }
  ],
  "recomendacoes": ["string"]
}"""


def _extract_json(text: str) -> str:
    """Remove blocos de markdown caso o modelo os inclua."""
    match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", text)
    if match:
        return match.group(1)
    return text.strip()


def run(client: anthropic.Anthropic, input_data: InputStrategist) -> ContentCalendar:
    metricas_txt = ""
    if input_data.metricas_mes_anterior:
        m = input_data.metricas_mes_anterior
        metricas_txt = f"""
Métricas do mês anterior:
- Posts mais salvos: {', '.join(m.posts_mais_salvos) or 'não informado'}
- Reels com maior retenção: {', '.join(m.reels_maior_retencao) or 'não informado'}
- CTAs com maior conversão: {', '.join(m.ctas_maior_conversao) or 'não informado'}
- Temas mais comentados: {', '.join(m.temas_mais_comentados) or 'não informado'}"""

    user_message = f"""Planeje o calendário de Instagram para: {input_data.mes_alvo}

Foco do mês: {input_data.foco_do_mes or 'crescimento geral de engajamento'}
Datas sazonais: {', '.join(input_data.datas_sazonais) or 'nenhuma específica'}
{metricas_txt}

Gere o calendário completo com 4 semanas, totalizando aproximadamente 28 posts (feed + reels + stories)."""

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=8000,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text
    calendar_data = json.loads(_extract_json(raw))
    return ContentCalendar(**calendar_data)
