"""Página do dashboard de segmentação de estudantes."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st


def render_segmentation(df: pd.DataFrame) -> None:
    """Renderiza a página de Segmentação de estudantes."""
    st.title("Segmentação de estudantes")
    st.caption("Clusters com base em notas (G1/G2/G3) e faltas (absences).")

    if "cluster" not in df.columns or "cluster_label" not in df.columns:
        st.error("Segmentação não encontrada no dataset. Execute o módulo de segmentação no pipeline.")
        return

    # 1) Gráfico de dispersão por cluster (G1 vs G3)
    st.subheader("1) Dispersão por cluster (G1 vs G3)")
    fig_scatter = px.scatter(
        df,
        x="g1",
        y="g3",
        color="cluster_label",
        hover_data=["absences", "g2", "final_grade"] if "final_grade" in df.columns else ["absences", "g2"],
        opacity=0.8,
    )
    fig_scatter.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="G1", yaxis_title="G3")
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.divider()

    # 2) Distribuição por cluster
    st.subheader("2) Distribuição por cluster")
    dist = df["cluster_label"].value_counts(dropna=False).rename_axis("cluster_label").reset_index(name="students")
    fig_dist = px.bar(dist, x="cluster_label", y="students", text="students")
    fig_dist.update_traces(textposition="outside", cliponaxis=False)
    fig_dist.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="", yaxis_title="Estudantes")
    st.plotly_chart(fig_dist, use_container_width=True)

    st.divider()

    # 3) Comparação de desempenho entre clusters
    st.subheader("3) Comparação de desempenho entre clusters")
    perf = (
        df.groupby("cluster_label", dropna=False)
        .agg(avg_g1=("g1", "mean"), avg_g2=("g2", "mean"), avg_g3=("g3", "mean"), avg_absences=("absences", "mean"))
        .reset_index()
    )
    perf_long = perf.melt(id_vars=["cluster_label"], var_name="metric", value_name="value")
    fig_perf = px.bar(perf_long, x="cluster_label", y="value", color="metric", barmode="group")
    fig_perf.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="", yaxis_title="Valor")
    st.plotly_chart(fig_perf, use_container_width=True)

    st.divider()
    with st.expander("💡 Insight para decisão", expanded=True):
        st.markdown(
            """Os alunos de **alto desempenho** são, em média, aqueles com **menor número de faltas** e notas G1, G2 e G3
            consistentemente mais altas. O cluster em risco concentra maior média de faltas e notas mais baixas ao longo
            do período. **Decisão sugerida:** usar a segmentação para desenhar ações diferenciadas: manter e valorizar
            práticas dos alunos de alto desempenho (incluindo assiduidade), oferecer reforço e monitoramento de frequência
            para o segmento intermediário e intervenção intensiva (acompanhamento pedagógico e de frequência) para o
            segmento em risco."""
        )

