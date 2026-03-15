"""Cálculos reutilizáveis de KPIs para o dashboard."""

from __future__ import annotations

import pandas as pd


def total_students(df: pd.DataFrame) -> int:
    """Número total de estudantes (linhas)."""
    return int(len(df))


def approval_rate(df: pd.DataFrame) -> float:
    """Taxa de aprovação como fração em [0, 1]. Requer coluna booleana `approved`."""
    if len(df) == 0:
        return 0.0
    if "approved" not in df.columns:
        raise ValueError("Coluna `approved` não encontrada. Execute feature engineering.")
    return float(df["approved"].mean())


def average_grade(df: pd.DataFrame) -> float:
    """Média da feature `average_grade`. Requer coluna `average_grade`."""
    if len(df) == 0:
        return 0.0
    if "average_grade" not in df.columns:
        raise ValueError("Coluna `average_grade` não encontrada. Execute feature engineering.")
    return float(df["average_grade"].mean())


def high_risk_students(df: pd.DataFrame) -> int:
    """Quantidade de estudantes sinalizados como alto risco. Requer coluna booleana `risk_index`."""
    if "risk_index" not in df.columns:
        raise ValueError("Coluna `risk_index` não encontrada. Execute feature engineering.")
    return int(df["risk_index"].sum())


def average_absences(df: pd.DataFrame) -> float:
    """Média de faltas. Requer coluna `absences`."""
    if len(df) == 0:
        return 0.0
    if "absences" not in df.columns:
        raise ValueError("Coluna `absences` não encontrada.")
    return float(df["absences"].mean())

