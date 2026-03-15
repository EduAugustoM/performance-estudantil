"""Recomendações de intervenção baseadas em regras.

Camada simples de suporte à decisão para transformar previsões de risco em ações.
"""

from __future__ import annotations

from typing import Sequence

import pandas as pd


def recommend_interventions(student: pd.Series) -> list[str]:
    """Gera recomendações para uma única linha de estudante.

    As regras são intencionalmente simples e interpretáveis para o contexto do dashboard.
    """
    recs: list[str] = []

    absences = float(student.get("absences", 0.0))
    studytime = float(student.get("studytime", 0.0))
    failures = float(student.get("failures", 0.0))
    avg_grade = float(student.get("average_grade", student.get("final_grade", student.get("g3", 0.0))))

    if absences >= 10:
        recs.append("Reduzir faltas (plano de presença + acompanhamento semanal)")
    if studytime and studytime <= 2:
        recs.append("Aumentar tempo de estudo (rotina e metas semanais)")
    if failures >= 2:
        recs.append("Tutoria acadêmica (reforço focado nas lacunas)")
    if avg_grade <= 10:
        recs.append("Revisão de conteúdos e exercícios dirigidos")

    if not recs:
        recs.append("Monitorar e manter o plano atual")

    return recs


def add_recommendations(
    df: pd.DataFrame,
    risk_col: str = "risk_prediction",
    out_col: str = "recommendations",
) -> pd.DataFrame:
    """Adiciona strings de recomendação para estudantes de alto risco."""
    if risk_col not in df.columns:
        raise ValueError(f"Coluna `{risk_col}` não encontrada.")
    out = df.copy()
    out[out_col] = ""
    mask = out[risk_col].astype(bool)
    out.loc[mask, out_col] = out.loc[mask].apply(lambda r: " • ".join(recommend_interventions(r)), axis=1)
    return out

