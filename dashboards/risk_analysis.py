"""Página do dashboard de análise de risco (analytics preditivo + alertas)."""

from __future__ import annotations

import io

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.recommendations import add_recommendations


def _to_csv_bytes(df: pd.DataFrame) -> bytes:
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")


def render_risk_analysis(df: pd.DataFrame, feature_importance: pd.DataFrame | None = None) -> None:
    """Detecção de risco: quais estudantes precisam de intervenção?"""
    st.title("Detecção de risco")
    st.caption("Pergunta de negócio: quais estudantes precisam de intervenção agora?")

    if "failure_probability" not in df.columns:
        st.error("`failure_probability` não encontrada. Execute o pipeline de modelagem no `app.py`.")
        return

    threshold = st.slider("Limiar de risco (probabilidade de reprovação)", 0.0, 1.0, 0.6, 0.05)
    df_view = df.copy()
    df_view["risk_prediction"] = df_view["failure_probability"].astype(float) > float(threshold)
    df_view = add_recommendations(df_view, risk_col="risk_prediction", out_col="recommendations")

    n_risk = int(df_view["risk_prediction"].sum())
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("Total de estudantes", f"{len(df_view):,}".replace(",", "."))
    with k2:
        st.metric("Estudantes em alto risco", f"{n_risk:,}".replace(",", "."))
    with k3:
        st.metric("Prob. média de reprovação", f"{df_view['failure_probability'].mean():.3f}")
    with k4:
        st.metric("Limiar de risco", f"{threshold:.2f}")

    if n_risk > 0:
        st.warning(f"⚠ {n_risk} estudantes em risco de reprovação (p > {threshold:.2f})")

    st.divider()

    # 1) Tabela de estudantes em alto risco
    st.subheader("1) Tabela de estudantes em alto risco")
    high_risk = df_view.loc[df_view["risk_prediction"]].sort_values("failure_probability", ascending=False)
    show_cols = [
        c
        for c in [
            "student_id",
            "school",
            "grade_level",
            "shift",
            "sex",
            "studytime",
            "failures",
            "absences",
            "g1",
            "g2",
            "g3",
            "final_grade",
            "failure_probability",
            "cluster_label",
            "recommendations",
        ]
        if c in high_risk.columns
    ]
    st.dataframe(high_risk.loc[:, show_cols], use_container_width=True, height=320)

    st.download_button(
        label="Baixar estudantes em alto risco (CSV)",
        data=_to_csv_bytes(high_risk.loc[:, show_cols] if show_cols else high_risk),
        file_name="estudantes_alto_risco.csv",
        mime="text/csv",
        disabled=len(high_risk) == 0,
    )

    st.divider()

    # 2) Distribuição da probabilidade de reprovação
    st.subheader("2) Distribuição da probabilidade de reprovação")
    fig_hist = px.histogram(df_view, x="failure_probability", nbins=30, color="risk_prediction")
    fig_hist.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Probabilidade de reprovação", yaxis_title="Estudantes")
    st.plotly_chart(fig_hist, use_container_width=True)

    st.divider()

    # 3) Principais fatores de risco (importância das features)
    st.subheader("3) Principais fatores de risco (importância das features)")
    if feature_importance is None or feature_importance.empty:
        st.info("Importância de features não disponível.")
    else:
        fi = feature_importance.copy()
        if "importance" in fi.columns:
            fi = fi.sort_values("importance", ascending=False).head(12)
            fig_fi = px.bar(fi, x="importance", y="feature", orientation="h")
            fig_fi.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Importância", yaxis_title="")
            st.plotly_chart(fig_fi, use_container_width=True)
        else:
            st.info("Formato inesperado para feature importance.")

    st.divider()
    with st.expander("💡 Insight para decisão", expanded=True):
        st.markdown(
            """O modelo de risco indica **quem** precisa de intervenção (probabilidade acima do limiar) e **por quê** (importância
            das features). As variáveis que mais impactam a previsão de reprovação — em geral notas anteriores (G1, G2),
            faltas e reprovações prévias — devem guiar as ações: reforço em disciplinas com notas baixas, controle de
            frequência e acompanhamento de quem já tem histórico de falhas. **Decisão sugerida:** ajustar o limiar conforme
            a capacidade de atendimento (limiar mais baixo = mais alunos sinalizados; mais alto = foco nos de maior risco)
            e priorizar a tabela de recomendações para planejar intervenções concretas por estudante."""
        )

