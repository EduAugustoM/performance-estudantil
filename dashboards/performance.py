"""Página do dashboard de análise de desempenho (visualizações avançadas)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src import eda_analysis


def render_performance_analysis(df: pd.DataFrame) -> None:
    """Renderiza a página de Análise de Desempenho."""
    st.title("Análise de desempenho")
    st.caption("EDA e relações entre variáveis-chave (notas, faltas e perfil).")

    # 1) Mapa de calor de correlação (numérico)
    st.subheader("1) Mapa de calor de correlação (features numéricas)")
    corr = eda_analysis.correlation_matrix(df)
    if corr.shape[0] == 0:
        st.info("Sem colunas numéricas suficientes para calcular correlações.")
    else:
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

    # 2) Dispersão: faltas vs nota final
    st.subheader("2) Dispersão: faltas vs nota final")
    scatter_df = eda_analysis.absences_vs_grades(df, grade_col="final_grade" if "final_grade" in df.columns else "g3")
    grade_col = scatter_df.columns[1]
    fig_scatter = px.scatter(
        scatter_df,
        x="absences",
        y=grade_col,
        opacity=0.7,
    )
    fig_scatter.update_layout(margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Nota final")
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.divider()

    # 3) Boxplot: nota por gênero
    st.subheader("3) Boxplot: nota por gênero")
    gender_col = "sex" if "sex" in df.columns else None
    if gender_col is None:
        st.warning("Coluna de gênero (`sex`) não encontrada no dataset.")
    else:
        fig_box = px.box(
            df,
            x=gender_col,
            y="final_grade" if "final_grade" in df.columns else "g3",
            points="all",
        )
        fig_box.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Gênero", yaxis_title="Nota final")
        st.plotly_chart(fig_box, use_container_width=True)

    st.divider()

    # 4) Gráfico de linha: evolução das notas (G1, G2, G3)
    st.subheader("4) Gráfico de linha: evolução das notas (G1, G2, G3)")
    cols = [c for c in ["g1", "g2", "g3"] if c in df.columns]
    if len(cols) < 2:
        st.info("Sem colunas suficientes para mostrar evolução (G1/G2/G3).")
        return

    # Média das notas por avaliação para tendência.
    evo = df.loc[:, cols].mean(axis=0).reset_index()
    evo.columns = ["assessment", "avg_grade"]
    order = pd.Categorical(evo["assessment"], categories=["g1", "g2", "g3"], ordered=True)
    evo["assessment"] = order
    evo = evo.sort_values("assessment")

    fig_line = px.line(evo, x="assessment", y="avg_grade", markers=True)
    fig_line.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="", yaxis_title="Nota média")
    st.plotly_chart(fig_line, use_container_width=True)

    st.divider()
    with st.expander("💡 Insight para decisão", expanded=True):
        st.markdown(
            """A análise de desempenho mostra que as **notas G1, G2 e G3** estão fortemente correlacionadas entre si e com
            a nota final, e que o aumento de **faltas** tende a se associar a notas mais baixas. A evolução média ao longo
            do período (G1 → G2 → G3) indica se a turma está evoluindo, estagnando ou regredindo. **Decisão sugerida:**
            priorizar acompanhamento de frequência (redução de faltas) e reforço contínuo desde o G1, pois desempenho
            inicial e assiduidade são preditores importantes do resultado final."""
        )

