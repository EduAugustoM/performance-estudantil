"""Ponto de entrada Streamlit do Painel de Desempenho dos Estudantes."""

from __future__ import annotations

import streamlit as st

from dashboards.overview import render_overview
from dashboards.performance import render_performance_analysis
from dashboards.insights import render_insights
from dashboards.risk_analysis import render_risk_analysis
from dashboards.segmentation import render_segmentation
from dashboards.student_profile import render_student_profile
from dashboards.documentation import render_documentation
from src.data_loader import load_student_performance_dataset
from src.data_processing import clean_student_dataset
from src.feature_engineering import add_analytical_features
from src.modeling import add_failure_probability, add_risk_flag, train_approval_model
from src.segmentation import segment_students_kmeans
from utils.filters import render_filter_panel


@st.cache_resource(show_spinner="Treinando modelo preditivo...")
def _train_model(df):
    return train_approval_model(df)


def _build_dataset():
    """Carrega, limpa, engenharia de features, segmentação e previsão de risco."""
    df_raw = load_student_performance_dataset()
    df_clean = clean_student_dataset(df_raw)
    df_feat = add_analytical_features(df_clean, random_seed=42)
    seg = segment_students_kmeans(df_feat, n_clusters=3, random_state=42)
    df_seg = seg.df

    model_result = _train_model(df_seg)
    df_pred = add_failure_probability(df_seg, model_result.model, model_result.feature_cols)
    df_pred = add_risk_flag(df_pred, threshold=0.6)
    return df_pred, model_result


def main() -> None:
    st.set_page_config(page_title="Painel de Desempenho dos Estudantes", layout="wide")

    with st.sidebar:
        st.title("Analytics Educacional")
        st.caption("UCI Student Performance (id=320)")

    df_all, model_result = _build_dataset()

    # Filtros globais (afetam todas as páginas)
    df, _filter_state = render_filter_panel(df_all)

    # Alerta de suporte à decisão (com base nos dados filtrados)
    n_risk = int(df["risk_prediction"].sum()) if "risk_prediction" in df.columns else 0
    if n_risk > 0:
        st.warning(f"⚠ {n_risk} estudantes em risco de reprovação")

    with st.sidebar:
        st.divider()
        st.subheader("Navegação")
        page = st.radio(
            "Páginas",
            ["Visão geral", "Desempenho", "Segmentação", "Detecção de risco", "Insights educacionais", "Documentação"],
            index=0,
        )

        # Exportação do conjunto filtrado
        st.divider()
        st.subheader("Exportar")
        st.download_button(
            "Baixar dataset filtrado (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="estudantes_filtrados.csv",
            mime="text/csv",
        )

    if page == "Visão geral":
        render_overview(df, df_all)
    elif page == "Desempenho":
        # Análise e perfil do estudante na mesma área
        view = st.radio("Visualização", ["Painel de desempenho", "Perfil do estudante"], horizontal=True)
        st.divider()
        if view == "Painel de desempenho":
            render_performance_analysis(df)
        else:
            render_student_profile(df)
    elif page == "Segmentação":
        render_segmentation(df)
    elif page == "Detecção de risco":
        render_risk_analysis(df, feature_importance=model_result.feature_importance)
    elif page == "Insights educacionais":
        render_insights(df)
    elif page == "Documentação":
        render_documentation(df)
    else:
        st.error("Página inválida.")


if __name__ == "__main__":
    main()

