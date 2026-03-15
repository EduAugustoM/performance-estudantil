"""Cálculos de Análise Exploratória de Dados (EDA).

Este módulo fornece funções reutilizáveis e testáveis que calculam artefatos de EDA.
A visualização é feita nos módulos de dashboard.
"""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd


def correlation_matrix(df: pd.DataFrame, numeric_cols: Iterable[str] | None = None) -> pd.DataFrame:
    """Calcula matriz de correlação para features numéricas.

    Args:
        df: DataFrame de entrada.
        numeric_cols: Lista opcional de colunas numéricas a incluir. Se None, usa todas.

    Returns:
        Matriz de correlação como DataFrame quadrado.
    """
    if numeric_cols is None:
        numeric_df = df.select_dtypes(include=[np.number])
    else:
        numeric_df = df.loc[:, list(numeric_cols)]
    return numeric_df.corr(numeric_only=True)


def grade_distributions(df: pd.DataFrame, grade_cols: Iterable[str] = ("g1", "g2", "g3")) -> pd.DataFrame:
    """Retorna distribuições de notas em formato longo para G1/G2/G3.

    Colunas de saída: assessment, grade
    """
    cols = [c for c in grade_cols if c in df.columns]
    if not cols:
        raise ValueError("Nenhuma coluna de notas encontrada (esperado: g1, g2, g3).")
    long_df = df.melt(value_vars=cols, var_name="assessment", value_name="grade")
    return long_df


def absences_vs_grades(df: pd.DataFrame, grade_col: str = "final_grade") -> pd.DataFrame:
    """Retorna um DataFrame com faltas e a coluna de nota alvo."""
    if "absences" not in df.columns:
        raise ValueError("Coluna `absences` não encontrada.")
    if grade_col not in df.columns:
        raise ValueError(f"Coluna `{grade_col}` não encontrada.")
    return df.loc[:, ["absences", grade_col]].copy()


def performance_by_gender(
    df: pd.DataFrame,
    gender_col: str = "sex",
    grade_col: str = "final_grade",
) -> pd.DataFrame:
    """Agrega desempenho por gênero.

    Returns:
        DataFrame com colunas: gender, avg_grade, n_students
    """
    if gender_col not in df.columns:
        raise ValueError(f"Coluna `{gender_col}` não encontrada (esperado: `sex`).")
    if grade_col not in df.columns:
        raise ValueError(f"Coluna `{grade_col}` não encontrada.")

    out = (
        df.groupby(gender_col, dropna=False)[grade_col]
        .agg(avg_grade="mean", n_students="count")
        .reset_index()
        .rename(columns={gender_col: "gender"})
    )
    return out


def performance_by_school(
    df: pd.DataFrame,
    school_col: str = "school",
    grade_col: str = "final_grade",
) -> pd.DataFrame:
    """Agrega desempenho por escola (simulada na engenharia de features)."""
    if school_col not in df.columns:
        raise ValueError("Coluna `school` não encontrada. Execute feature engineering.")
    if grade_col not in df.columns:
        raise ValueError(f"Coluna `{grade_col}` não encontrada.")

    out = (
        df.groupby(school_col, dropna=False)[grade_col]
        .agg(avg_grade="mean", n_students="count")
        .reset_index()
        .rename(columns={school_col: "school"})
    )
    return out

