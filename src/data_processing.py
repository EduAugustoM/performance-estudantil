"""Etapas de limpeza e padronização dos dados.

Este módulo transforma o DataFrame bruto do UCI em um conjunto limpo e pronto
para análise, mantendo as responsabilidades estritamente no pipeline de dados.
"""

from __future__ import annotations

import re
from typing import Iterable

import numpy as np
import pandas as pd


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Retorna uma cópia do df com nomes de colunas padronizados em snake_case minúsculo."""
    out = df.copy()

    def _clean(col: str) -> str:
        col = col.strip().lower()
        col = re.sub(r"[^\w\s-]", "", col)  # drop punctuation
        col = re.sub(r"[\s-]+", "_", col)  # spaces/dashes -> underscore
        col = re.sub(r"_+", "_", col).strip("_")
        return col

    out.columns = [_clean(str(c)) for c in out.columns]
    return out


def _fill_missing_values(df: pd.DataFrame, exclude: Iterable[str] | None = None) -> pd.DataFrame:
    """Preenche valores ausentes com padrões robustos (mediana para numéricos, moda para categóricos)."""
    out = df.copy()
    exclude_set = set(exclude or [])

    for col in out.columns:
        if col in exclude_set:
            continue

        if not out[col].isna().any():
            continue

        if pd.api.types.is_numeric_dtype(out[col]):
            median = out[col].median()
            out[col] = out[col].fillna(median)
        else:
            # Moda pode ser vazia se todos forem NaN; fallback para "unknown"
            mode = out[col].mode(dropna=True)
            fill_value = mode.iloc[0] if len(mode) else "unknown"
            out[col] = out[col].fillna(fill_value)

    return out


def clean_student_dataset(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Limpa o dataset bruto e retorna um DataFrame final limpo.

    Etapas:
    - Padroniza nomes das colunas (snake_case)
    - Converte colunas numéricas conhecidas quando presentes
    - Trata valores ausentes
    - Deduplicação básica
    """
    df = standardize_column_names(df_raw)

    # Converte campos comumente usados quando presentes (sem efeito se ausentes).
    numeric_candidates = ["g1", "g2", "g3", "absences", "studytime", "failures"]
    for col in numeric_candidates:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove linhas duplicadas para evitar contagem dupla nos dashboards.
    df = df.drop_duplicates().reset_index(drop=True)

    # ID estável para fluxos de produto (perfil, exportações, joins).
    # O dataset original não possui identificador explícito do estudante.
    df.insert(0, "student_id", (df.index + 1).astype(int))

    df = _fill_missing_values(df)

    # Substitui inf/-inf que podem quebrar agregações e gráficos.
    df = df.replace([np.inf, -np.inf], np.nan)
    df = _fill_missing_values(df)

    return df

