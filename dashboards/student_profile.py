"""Página Perfil do estudante.

Simula a experiência de uma plataforma educacional com visão por estudante.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st


def render_student_profile(df: pd.DataFrame) -> None:
    """Perfil do estudante: o que está acontecendo com um estudante específico?"""
    st.title("Perfil do estudante")
    st.caption("Pergunta de negócio: como está a trajetória e o risco de um estudante específico?")

    if "student_id" not in df.columns:
        st.error("`student_id` não encontrado. Verifique o pipeline de limpeza.")
        return

    student_id = st.selectbox("Selecione um estudante", options=df["student_id"].tolist())
    row = df.loc[df["student_id"] == student_id].iloc[0]

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.metric("ID do estudante", int(row["student_id"]))
    with k2:
        st.metric("Nota final", f"{float(row.get('final_grade', row.get('g3', 0))):.1f}")
    with k3:
        if "failure_probability" in df.columns:
            st.metric("Prob. de reprovação", f"{float(row['failure_probability']):.2f}")
        else:
            st.metric("Prob. de reprovação", "—")
    with k4:
        st.metric("Cluster", str(row.get("cluster_label", "—")))
    with k5:
        st.metric("Faltas", f"{float(row.get('absences', 0)):.0f}")

    st.divider()

    c1, c2 = st.columns([2, 1])

    with c1:
        st.subheader("Evolução das notas")
        grades = pd.DataFrame(
            {
                "assessment": ["G1", "G2", "G3"],
                "grade": [row.get("g1"), row.get("g2"), row.get("g3")],
            }
        )
        fig = px.line(grades, x="assessment", y="grade", markers=True)
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="", yaxis_title="Nota")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Informações do estudante")
        info_keys = [
            "school",
            "grade_level",
            "shift",
            "sex",
            "studytime",
            "failures",
            "attendance_rate",
            "approved",
            "risk_prediction",
        ]
        info = {k: row.get(k) for k in info_keys if k in df.columns}
        st.json(info)

    st.divider()
    with st.expander("💡 Insight para decisão", expanded=True):
        st.markdown(
            """O perfil individual permite **acompanhar a trajetória** (evolução G1 → G2 → G3) e o **nível de risco** de reprovação.
            Estudantes com probabilidade de reprovação elevada ou em cluster de risco beneficiam de intervenção dirigida
            (reforço, monitoramento de faltas, tempo de estudo). Use as recomendações da página **Detecção de risco** em
            conjunto com este perfil para priorizar ações e comunicar com a família ou o próprio estudante."""
        )

