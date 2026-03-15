"""Página de Insights educacionais (insights automáticos para suporte à decisão)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from src import eda_analysis


def _absences_trendline(df: pd.DataFrame, x_col: str, y_col: str):
    """Retorna um trace Plotly de linha de tendência linear usando numpy.polyfit."""
    clean = df[[x_col, y_col]].dropna()
    if len(clean) < 2:
        return None
    x = clean[x_col].astype(float).to_numpy()
    y = clean[y_col].astype(float).to_numpy()
    m, b = np.polyfit(x, y, 1)
    x_line = np.linspace(x.min(), x.max(), 50)
    y_line = m * x_line + b
    return go.Scatter(x=x_line, y=y_line, mode="lines", name="Tendência")


def render_insights(df: pd.DataFrame) -> None:
    """Insights educacionais: quais fatores impactam o sucesso do estudante?"""
    st.title("Insights educacionais")
    st.caption("Pergunta de negócio: quais fatores têm maior impacto no sucesso do estudante?")

    st.subheader("Principais fatores correlacionados com o sucesso do estudante")
    corr = eda_analysis.correlation_matrix(df)
    target = "final_grade" if "final_grade" in df.columns else ("g3" if "g3" in df.columns else None)
    if target and target in corr.columns:
        top = (
            corr[target]
            .drop(labels=[target], errors="ignore")
            .dropna()
            .abs()
            .sort_values(ascending=False)
            .head(8)
            .reset_index()
        )
        top.columns = ["feature", "abs_corr_with_final_grade"]
        st.dataframe(top, use_container_width=True, height=260)
    else:
        st.info("Sem colunas numéricas suficientes para gerar correlações.")

    st.divider()

    st.subheader("Mapa de calor de correlação")
    if corr.shape[0] > 0:
        fig_corr = px.imshow(
            corr,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu",
            zmin=-1,
            zmax=1,
        )
        fig_corr.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_corr, use_container_width=True)

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Tempo de estudo vs nota")
        if "studytime" not in df.columns:
            st.info("Coluna `studytime` não encontrada.")
        else:
            fig = px.scatter(
                df,
                x="studytime",
                y="final_grade" if "final_grade" in df.columns else "g3",
                color="school" if "school" in df.columns else None,
                opacity=0.7,
            )
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Tempo de estudo", yaxis_title="Nota final")
            st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Faltas vs nota final (linha de tendência)")
        if "absences" not in df.columns:
            st.info("Coluna `absences` não encontrada.")
        else:
            y_col = "final_grade" if "final_grade" in df.columns else "g3"
            fig = px.scatter(df, x="absences", y=y_col, opacity=0.6)
            trend = _absences_trendline(df, "absences", y_col)
            if trend is not None:
                fig.add_trace(trend)
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Faltas", yaxis_title="Nota final")
            st.plotly_chart(fig, use_container_width=True)

    st.divider()
    with st.expander("💡 Insight para decisão", expanded=True):
        st.markdown(
            """Os fatores mais correlacionados com a nota final (G2, G1, tempo de estudo, faltas) apontam **alavancas de
            decisão**: investir em **tempo de estudo** e em **redução de faltas** tende a impactar positivamente o desempenho.
            A linha de tendência no gráfico faltas vs nota evidencia que, em média, mais faltas se associam a notas menores.
            **Decisão sugerida:** usar esses fatores para desenhar políticas educacionais (reforço de estudo orientado,
            campanhas de frequência, acompanhamento de alunos com muitas faltas) e para comunicar à comunidade escolar
            a importância da assiduidade e do estudo regular como fatores que influenciam o sucesso."""
        )

