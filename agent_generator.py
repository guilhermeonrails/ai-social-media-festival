"""Agent 2 — Content Generator
Gera o conteúdo textual final (legenda, roteiro de reel, sequência de stories)
a partir de cada PostPlan produzido pelo Agente 1.
Usa claude-sonnet-4-6 com cache no system prompt.
"""

from __future__ import annotations

import anthropic

from models import GeneratedContent, PostPlan

SYSTEM_PROMPT = """Você é um copywriter especializado em marcas wellness brasileiras.

Sua tarefa é gerar conteúdo pronto para Instagram de uma marca de kombucha premium.

PÚBLICO: adultos de 30 a 50 anos com interesse em saúde, energia e qualidade de vida.
TOM: leve, sofisticado, inspirador — NUNCA técnico demais, clínico ou infantilizado.

FÓRMULA OBRIGATÓRIA — FEED E CARROSSEL:
1. Hook forte     — 1 frase impactante que gera curiosidade ou identifica uma dor
2. Desenvolvimento — educação simples e objetiva (2 a 4 frases)
3. Conexão emocional — mostra o lifestyle saudável possível e real (1 a 2 frases)
4. CTA            — direto, leve, sem pressão

FÓRMULA OBRIGATÓRIA — REEL (estrutura temporal de 30s):
0–3s   → Hook extremamente forte (frase ou pergunta impactante)
3–10s  → Dor ou curiosidade (identificação com o público)
10–20s → Solução com lifestyle (produto inserido de forma natural)
20–30s → Produto em destaque + CTA

FÓRMULA OBRIGATÓRIA — STORY (sequência de cards):
Card 1 → Gancho ou pergunta
Card 2 → Conteúdo ou dica curta
Card 3 → Prova social ou bastidor
Card 4 → Enquete ou CTA suave
Card 5 → (opcional) Resposta ou reforço de marca

CTAs DISPONÍVEIS:
- Relacionamento: "Você já experimentou kombucha?" / "Qual sabor combina com sua rotina?"
- Compartilhamento: "Envie para alguém que precisa desacelerar." / "Marca quem te apresentou ao kombucha."
- Venda: "Peça pelo direct." / "Conheça nossos sabores." / "Descubra seu sabor ideal."

REGRAS ABSOLUTAS:
- NUNCA usar termos médicos ou clínicos
- NUNCA fazer promessas de cura ou resultados garantidos
- NUNCA usar tom de pressão em vendas ("compre agora", "última chance")
- NUNCA usar gírias excessivas ou linguagem infantilizada
- O produto deve aparecer de forma natural, nunca forçada
- Frases curtas, vocabulário acessível mas sofisticado
- Sem hashtags genéricas

Para REEL: estruture claramente por cena com timecode, inclua sugestão de mood visual.
Para STORY: estruture claramente por card com tipo de interação (enquete, pergunta, etc).
Para FEED: entregue a legenda completa pronta para publicação."""


def _build_user_message(post: PostPlan, tema_central: str, semana: int) -> str:
    return f"""Gere o conteúdo para o seguinte post:

Semana: {semana} — Tema central: {tema_central}
Dia: {post.dia}
Tipo: {post.tipo}
Pilar: {post.pilar}
Categoria: {post.categoria}
Hook sugerido: {post.hook}
CTA desejado: {post.cta}

Use o hook sugerido como ponto de partida (pode refiná-lo).
Aplique a fórmula correta para o tipo "{post.tipo}"."""


def run(
    client: anthropic.Anthropic,
    post: PostPlan,
    tema_central: str,
    semana: int,
) -> GeneratedContent:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": _build_user_message(post, tema_central, semana),
            }
        ],
    )

    return GeneratedContent(
        semana=semana,
        dia=post.dia,
        tipo=post.tipo,
        pilar=post.pilar,
        hook_original=post.hook,
        conteudo=response.content[0].text,
    )
