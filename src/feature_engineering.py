"""Engenharia de features para análise.

Adiciona indicadores de desempenho derivados e simula uma estrutura escolar
simples para permitir filtros e agregações no dashboard.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def add_analytical_features(
    df_clean: pd.DataFrame,
    random_seed: int = 42,
) -> pd.DataFrame:
    """Cria novas features analíticas necessárias para o dashboard.

    Features:
    - average_grade: média(G1, G2, G3)
    - final_grade: alias para G3 (usado de forma consistente a jusante)
    - approved: final_grade >= 10
    - attendance_rate: derivada das faltas
    - risk_index: flag de risco por regras (muitas faltas + notas baixas)
    - school: simulada (4 escolas)
    - grade_level: simulado (3 níveis)
    - shift: simulado (manhã/tarde)
    """
    df = df_clean.copy()
    rng = np.random.default_rng(random_seed)

    required = {"g1", "g2", "g3", "absences"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(
            "Dataset não contém colunas necessárias para features: "
            f"{', '.join(missing)}. Verifique o pipeline de limpeza/padronização."
        )

    df["final_grade"] = df["g3"]
    df["average_grade"] = df[["g1", "g2", "g3"]].mean(axis=1)
    df["approved"] = df["final_grade"] >= 10

    # Proxy de presença: mais faltas => menor attendance_rate.
    max_abs = float(df["absences"].max()) if len(df) else 0.0
    denom = max(max_abs, 1.0)
    df["attendance_rate"] = (1.0 - (df["absences"] / denom)).clip(0.0, 1.0)

    # Risco: muitas faltas E nota média baixa (limiares baseados nos dados).
    abs_thr = float(df["absences"].quantile(0.75))
    grade_thr = float(df["average_grade"].quantile(0.25))
    df["risk_index"] = (df["absences"] >= abs_thr) & (df["average_grade"] <= grade_thr)

    # Estrutura escolar simulada para filtros do dashboard.
    schools = np.array(["Escola A", "Escola B", "Escola C", "Escola D"], dtype=object)
    grade_levels = np.array(["Nível 1", "Nível 2", "Nível 3"], dtype=object)
    shifts = np.array(["Manhã", "Tarde"], dtype=object)

    df["school"] = rng.choice(schools, size=len(df), replace=True)
    df["grade_level"] = rng.choice(grade_levels, size=len(df), replace=True)
    df["shift"] = rng.choice(shifts, size=len(df), replace=True)

    return df

