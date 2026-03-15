"""Painel de filtros globais (barra lateral do Streamlit).

Centraliza a lógica de filtros para garantir consistência entre páginas
e evitar duplicação de código.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import streamlit as st


@dataclass(frozen=True)
class FilterState:
    """Valores dos filtros selecionados."""

    school: list[str]
    grade_level: list[str]
    gender: list[str]
    studytime: list[int]
    absences_range: tuple[int, int]


def _sorted_unique(series: pd.Series) -> list:
    vals = series.dropna().unique().tolist()
    try:
        return sorted(vals)
    except TypeError:
        return sorted(vals, key=lambda x: str(x))


def render_filter_panel(df: pd.DataFrame) -> tuple[pd.DataFrame, FilterState]:
    """Renderiza os filtros na barra lateral e retorna DataFrame filtrado + estado."""
    with st.sidebar:
        st.subheader("Filtros")

        # Escola
        schools = _sorted_unique(df["school"]) if "school" in df.columns else []
        school_sel = st.multiselect("Escola", options=schools, default=schools)

        # Nível de ensino
        grades = _sorted_unique(df["grade_level"]) if "grade_level" in df.columns else []
        grade_sel = st.multiselect("Nível de ensino", options=grades, default=grades)

        # Gênero (UCI usa 'sex' tipicamente)
        gender_col = "sex" if "sex" in df.columns else None
        genders = _sorted_unique(df[gender_col]) if gender_col else []
        gender_sel = st.multiselect("Gênero", options=genders, default=genders)

        # Tempo de estudo (categórico 1..4 neste dataset)
        study_vals = _sorted_unique(df["studytime"]) if "studytime" in df.columns else []
        study_sel = st.multiselect("Tempo de estudo", options=study_vals, default=study_vals)

        # Intervalo de faltas
        if "absences" in df.columns and len(df):
            min_abs = int(df["absences"].min())
            max_abs = int(df["absences"].max())
        else:
            min_abs, max_abs = 0, 0
        abs_range = st.slider("Intervalo de faltas", min_abs, max_abs, (min_abs, max_abs))

    out = df.copy()
    if "school" in out.columns and school_sel:
        out = out[out["school"].isin(school_sel)]
    if "grade_level" in out.columns and grade_sel:
        out = out[out["grade_level"].isin(grade_sel)]
    if gender_col and gender_sel:
        out = out[out[gender_col].isin(gender_sel)]
    if "studytime" in out.columns and study_sel:
        out = out[out["studytime"].isin(study_sel)]
    if "absences" in out.columns:
        out = out[(out["absences"] >= abs_range[0]) & (out["absences"] <= abs_range[1])]

    state = FilterState(
        school=school_sel,
        grade_level=grade_sel,
        gender=gender_sel,
        studytime=[int(x) for x in study_sel] if len(study_sel) else [],
        absences_range=(int(abs_range[0]), int(abs_range[1])),
    )
    return out.reset_index(drop=True), state

