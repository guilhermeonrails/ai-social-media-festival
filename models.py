from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel


class MetricasMesAnterior(BaseModel):
    posts_mais_salvos: list[str] = []
    reels_maior_retencao: list[str] = []
    ctas_maior_conversao: list[str] = []
    temas_mais_comentados: list[str] = []


class InputStrategist(BaseModel):
    mes_alvo: str
    metricas_mes_anterior: Optional[MetricasMesAnterior] = None
    datas_sazonais: list[str] = []
    foco_do_mes: str = ""


class PostPlan(BaseModel):
    dia: str
    tipo: Literal["feed", "reel", "story"]
    pilar: str
    categoria: Literal["valor", "branding", "venda"]
    hook: str
    cta: Literal["relacionamento", "compartilhamento", "venda"]


class WeekPlan(BaseModel):
    semana: int
    tema_central: str
    posts: list[PostPlan]


class ContentCalendar(BaseModel):
    mes: str
    semanas: list[WeekPlan]
    recomendacoes: list[str]


class GeneratedContent(BaseModel):
    semana: int
    dia: str
    tipo: str
    pilar: str
    hook_original: str
    conteudo: str
