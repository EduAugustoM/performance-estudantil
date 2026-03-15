"""Construtores de gráficos Plotly Express para o dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px


def students_by_school(df: pd.DataFrame):
    """Gráfico de barras: distribuição de estudantes por escola."""
    if "school" not in df.columns:
        raise ValueError("Coluna `school` não encontrada. Execute feature engineering.")

    counts = df["school"].value_counts(dropna=False).rename_axis("school").reset_index(name="students")
    fig = px.bar(counts, x="school", y="students", text="students")
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Estudantes", xaxis_title="")
    return fig


def students_by_grade_level(df: pd.DataFrame):
    """Gráfico de barras: distribuição de estudantes por nível de ensino."""
    if "grade_level" not in df.columns:
        raise ValueError("Coluna `grade_level` não encontrada. Execute feature engineering.")

    counts = (
        df["grade_level"].value_counts(dropna=False).rename_axis("grade_level").reset_index(name="students")
    )
    fig = px.bar(counts, x="grade_level", y="students", text="students")
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Estudantes", xaxis_title="")
    return fig


def final_grade_histogram(df: pd.DataFrame, nbins: int = 20):
    """Histograma: distribuição da nota final."""
    col = "final_grade" if "final_grade" in df.columns else "g3"
    if col not in df.columns:
        raise ValueError("Coluna de nota final não encontrada (`final_grade`/`g3`).")

    fig = px.histogram(df, x=col, nbins=nbins)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Nota final", yaxis_title="Estudantes")
    return fig

