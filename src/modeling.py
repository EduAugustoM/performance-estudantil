"""Modelagem preditiva para aprovação e risco do estudante.

Treina um classificador para prever `approved` e produz probabilidades de
reprovação para suporte à decisão.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split


@dataclass(frozen=True)
class ApprovalModelResult:
    """Container para artefatos do modelo de aprovação."""

    model: RandomForestClassifier
    feature_cols: tuple[str, ...]
    metrics: dict[str, float]
    feature_importance: pd.DataFrame


def train_approval_model(
    df: pd.DataFrame,
    feature_cols: tuple[str, ...] = ("g1", "g2", "absences", "studytime", "failures"),
    target_col: str = "approved",
    test_size: float = 0.2,
    random_state: int = 42,
) -> ApprovalModelResult:
    """Treina um RandomForestClassifier para prever aprovação do estudante.

    Retorna modelo + métricas de holdout + importância das features.
    """
    missing = [c for c in list(feature_cols) + [target_col] if c not in df.columns]
    if missing:
        raise ValueError(f"Colunas necessárias para modelagem ausentes: {', '.join(missing)}")

    X = df.loc[:, list(feature_cols)].astype(float)
    y = df[target_col].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if y.nunique() > 1 else None,
    )

    model = RandomForestClassifier(
        n_estimators=400,
        max_depth=None,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=random_state,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else model.predict(X_test)
    pred = (proba >= 0.5).astype(int)

    metrics: dict[str, float] = {"accuracy": float(accuracy_score(y_test, pred))}
    if y_test.nunique() > 1:
        metrics["roc_auc"] = float(roc_auc_score(y_test, proba))

    fi = pd.DataFrame(
        {"feature": list(feature_cols), "importance": model.feature_importances_.astype(float)}
    ).sort_values("importance", ascending=False, ignore_index=True)

    return ApprovalModelResult(model=model, feature_cols=feature_cols, metrics=metrics, feature_importance=fi)


def add_failure_probability(
    df: pd.DataFrame,
    model: RandomForestClassifier,
    feature_cols: tuple[str, ...],
    out_col: str = "failure_probability",
) -> pd.DataFrame:
    """Adiciona probabilidade de reprovação (P(não aprovado)) como nova coluna."""
    X = df.loc[:, list(feature_cols)].astype(float)
    p_approved = model.predict_proba(X)[:, 1]
    out = df.copy()
    out[out_col] = (1.0 - p_approved).astype(float)
    return out


def add_risk_flag(
    df: pd.DataFrame,
    failure_probability_col: str = "failure_probability",
    threshold: float = 0.6,
    out_col: str = "risk_prediction",
) -> pd.DataFrame:
    """Marca estudantes com probabilidade de reprovação acima do limiar."""
    if failure_probability_col not in df.columns:
        raise ValueError(f"Coluna `{failure_probability_col}` não encontrada. Gere probabilidades primeiro.")
    out = df.copy()
    out[out_col] = out[failure_probability_col].astype(float) > float(threshold)
    return out

