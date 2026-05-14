"""Orquestrador principal do sistema de geração de conteúdo.

Fluxo:
  1. Recebe os parâmetros de entrada (mês, métricas, foco)
  2. Agente 1 (Strategist) gera o calendário editorial em JSON
  3. Agente 2 (Generator) gera o conteúdo final para cada post do calendário
  4. Salva os resultados em output/<mes>.json
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

import agent_generator
import agent_strategist
from models import InputStrategist, MetricasMesAnterior

load_dotenv()


# ---------------------------------------------------------------------------
# Configuração de exemplo — edite ou substitua por inputs dinâmicos
# ---------------------------------------------------------------------------
EXEMPLO_INPUT = InputStrategist(
    mes_alvo="Junho 2026",
    foco_do_mes="Lançamento do novo sabor Hibisco com Gengibre",
    datas_sazonais=[
        "12 de Junho — Dia dos Namorados",
        "21 de Junho — Início do inverno",
        "Semana de detox pós-festas juninas",
    ],
    metricas_mes_anterior=MetricasMesAnterior(
        posts_mais_salvos=[
            "Post sobre saúde intestinal e humor",
            "Carrossel 3 hábitos matinais saudáveis",
        ],
        reels_maior_retencao=[
            "Reel rotina matinal com kombucha",
        ],
        ctas_maior_conversao=["CTA de compartilhamento"],
        temas_mais_comentados=["Energia sem cafeína", "Substitutos do refrigerante"],
    ),
)
# ---------------------------------------------------------------------------


def _salvar_output(mes: str, dados: dict) -> Path:
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    slug = mes.lower().replace(" ", "_")
    path = output_dir / f"{slug}.json"
    path.write_text(json.dumps(dados, ensure_ascii=False, indent=2))
    return path


def _imprimir_conteudo(conteudos: list[dict]) -> None:
    for item in conteudos:
        print(f"\n{'='*60}")
        print(f"  Semana {item['semana']} | {item['dia']} | {item['tipo'].upper()} | {item['pilar']}")
        print(f"  Hook original: {item['hook_original']}")
        print(f"{'='*60}")
        print(item["conteudo"])


def run(input_data: InputStrategist | None = None) -> None:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("Erro: defina ANTHROPIC_API_KEY no arquivo .env", file=sys.stderr)
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    if input_data is None:
        input_data = EXEMPLO_INPUT

    # ------------------------------------------------------------------
    # Etapa 1 — Agente 1: gera o calendário editorial
    # ------------------------------------------------------------------
    print(f"\n[Agente 1] Gerando calendário para {input_data.mes_alvo}...")
    calendario = agent_strategist.run(client, input_data)

    total_posts = sum(len(s.posts) for s in calendario.semanas)
    print(f"[Agente 1] Calendário gerado: {len(calendario.semanas)} semanas, {total_posts} posts")

    if calendario.recomendacoes:
        print("\n[Agente 1] Recomendações:")
        for rec in calendario.recomendacoes:
            print(f"  • {rec}")

    # ------------------------------------------------------------------
    # Etapa 2 — Agente 2: gera o conteúdo final para cada post
    # ------------------------------------------------------------------
    print(f"\n[Agente 2] Gerando conteúdo para {total_posts} posts...\n")

    conteudos_gerados: list[dict] = []
    contador = 0

    for semana in calendario.semanas:
        for post in semana.posts:
            contador += 1
            print(
                f"  [{contador}/{total_posts}] Semana {semana.semana} | "
                f"{post.dia} | {post.tipo} | {post.pilar}"
            )
            conteudo = agent_generator.run(
                client,
                post=post,
                tema_central=semana.tema_central,
                semana=semana.semana,
            )
            conteudos_gerados.append(conteudo.model_dump())

    # ------------------------------------------------------------------
    # Salva e exibe resultados
    # ------------------------------------------------------------------
    output_data = {
        "calendario": calendario.model_dump(),
        "conteudos": conteudos_gerados,
    }

    path = _salvar_output(input_data.mes_alvo, output_data)
    print(f"\n[OK] Conteúdo salvo em: {path}")

    _imprimir_conteudo(conteudos_gerados)


if __name__ == "__main__":
    run()
