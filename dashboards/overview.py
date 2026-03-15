"""Página do dashboard Visão geral.

Contém cards de KPI e distribuições principais para uma visão situacional rápida.
"""

from __future__ import annotations

import streamlit as st

from utils import charts, metrics


def _delta_fmt(value: float, baseline: float, is_pct: bool = False) -> str | None:
    if baseline == 0 and value == 0:
        return None
    delta = value - baseline
    if is_pct:
        return f"{delta * 100:+.1f} pp"
    return f"{delta:+.2f}"


def render_overview(df_filtered, df_all):
    """Visão geral: qual é o estado geral do desempenho dos estudantes?"""
    st.title("Visão geral")
    st.caption("Pergunta de negócio: qual é o estado geral do desempenho dos estudantes?")

    # --- KPIs
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

    total_f = metrics.total_students(df_filtered)
    total_a = metrics.total_students(df_all)
    avg_grade_f = metrics.average_grade(df_filtered)
    avg_grade_a = metrics.average_grade(df_all)
    appr_f = metrics.approval_rate(df_filtered)
    appr_a = metrics.approval_rate(df_all)
    risk_f = metrics.high_risk_students(df_filtered)
    risk_a = metrics.high_risk_students(df_all)
    abs_f = metrics.average_absences(df_filtered)
    abs_a = metrics.average_absences(df_all)

    with kpi1:
        st.metric(
            "Total de estudantes",
            f"{total_f:,}".replace(",", "."),
            delta=f"{(total_f - total_a):+d}" if total_a else None,
        )
    with kpi2:
        st.metric("Nota média", f"{avg_grade_f:.2f}", delta=_delta_fmt(avg_grade_f, avg_grade_a))
    with kpi3:
        st.metric("Taxa de aprovação", f"{appr_f * 100:.1f}%", delta=_delta_fmt(appr_f, appr_a, is_pct=True))
    with kpi4:
        st.metric(
            "Estudantes em alto risco",
            f"{risk_f:,}".replace(",", "."),
            delta=f"{(risk_f - risk_a):+d}" if total_a else None,
        )
    with kpi5:
        st.metric("Média de faltas", f"{abs_f:.2f}", delta=_delta_fmt(abs_f, abs_a))

    st.divider()

    # --- Distribuições
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Estudantes por escola")
        st.plotly_chart(charts.students_by_school(df_filtered), use_container_width=True)
    with c2:
        st.subheader("Estudantes por nível de ensino")
        st.plotly_chart(charts.students_by_grade_level(df_filtered), use_container_width=True)

    st.subheader("Distribuição da nota final")
    st.plotly_chart(charts.final_grade_histogram(df_filtered), use_container_width=True)

    st.divider()
    with st.expander("💡 Insight para decisão", expanded=True):
        st.markdown(
            """A partir dos gráficos e indicadores desta visão geral, observa-se o **ritmo de aprovação** e a **distribuição**
            dos estudantes por escola e nível. Quando a taxa de aprovação se mantém estável e a nota média permanece
            acima do limiar (10), o corpo discente está em trajetória adequada. Já o indicador de **estudantes em alto risco**
            e a **média de faltas** sinalizam onde concentrar esforços: escolas ou níveis com delta negativo em aprovação
            ou com mais alunos em risco merecem prioridade em ações de acompanhamento e intervenção pedagógica."""
        )

