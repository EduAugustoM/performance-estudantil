"""Segmentação de estudantes por clustering.

Este módulo identifica grupos de estudantes com base em notas e faltas e
adiciona rótulos de cluster ao dataset.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


@dataclass(frozen=True)
class SegmentationResult:
    """Objeto de resultado da segmentação de estudantes."""

    df: pd.DataFrame
    model: KMeans
    scaler: StandardScaler
    cluster_summary: pd.DataFrame


def _compute_cluster_labels(
    df_with_cluster: pd.DataFrame,
    cluster_col: str,
    grade_cols: tuple[str, str, str] = ("g1", "g2", "g3"),
    absences_col: str = "absences",
) -> dict[int, str]:
    """Mapeia IDs de cluster para rótulos legíveis: alto/médio/em risco."""
    centers = (
        df_with_cluster.groupby(cluster_col, dropna=False)[list(grade_cols) + [absences_col]]
        .mean()
        .reset_index()
    )
    # Notas mais altas e menos faltas => melhor desempenho.
    grade_mean = centers[list(grade_cols)].mean(axis=1)
    score = grade_mean - 0.25 * centers[absences_col]
    centers = centers.assign(_score=score)
    order = centers.sort_values("_score", ascending=False)[cluster_col].tolist()

    if len(order) != 3:
        # Fallback para k inesperado; rotula por ordem mesmo assim.
        labels = {}
        for i, cid in enumerate(order):
            labels[int(cid)] = f"Cluster {i+1}"
        return labels

    return {int(order[0]): "Alto desempenho", int(order[1]): "Desempenho médio", int(order[2]): "Em risco"}


def segment_students_kmeans(
    df: pd.DataFrame,
    n_clusters: int = 3,
    random_state: int = 42,
    cluster_col: str = "cluster",
) -> SegmentationResult:
    """Agrupa estudantes com KMeans sobre G1, G2, G3 e faltas.

    Args:
        df: DataFrame de entrada (espera g1/g2/g3/absences).
        n_clusters: Número de clusters.
        random_state: Semente aleatória para reprodutibilidade.
        cluster_col: Nome da coluna para o id do cluster.

    Returns:
        SegmentationResult com DataFrame contendo colunas de cluster e resumo.
    """
    required = ["g1", "g2", "g3", "absences"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Colunas necessárias para segmentação ausentes: {', '.join(missing)}")

    features = df.loc[:, required].astype(float)

    scaler = StandardScaler()
    X = scaler.fit_transform(features)

    model = KMeans(n_clusters=n_clusters, n_init="auto", random_state=random_state)
    clusters = model.fit_predict(X)

    out = df.copy()
    out[cluster_col] = clusters.astype(int)

    label_map = _compute_cluster_labels(out, cluster_col=cluster_col)
    out["cluster_label"] = out[cluster_col].map(label_map).astype("category")

    summary = (
        out.groupby(["cluster", "cluster_label"], dropna=False)
        .agg(
            students=("cluster", "size"),
            avg_g1=("g1", "mean"),
            avg_g2=("g2", "mean"),
            avg_g3=("g3", "mean"),
            avg_absences=("absences", "mean"),
            avg_final=("final_grade", "mean") if "final_grade" in out.columns else ("g3", "mean"),
        )
        .reset_index()
        .sort_values(["cluster_label", "cluster"])
    )

    return SegmentationResult(df=out, model=model, scaler=scaler, cluster_summary=summary)

