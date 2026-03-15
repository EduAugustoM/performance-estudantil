"""Utilitários de carregamento de dados para o painel de desempenho dos estudantes.

Este módulo é responsável apenas por buscar os dados brutos e retorná-los como
um DataFrame pandas. Utiliza cache compatível com Streamlit.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from ucimlrepo import fetch_ucirepo


@st.cache_data(show_spinner="Carregando dataset (UCI)...", ttl=60 * 60 * 24)
def load_student_performance_dataset(uci_id: int = 320) -> pd.DataFrame:
    """Carrega o dataset UCI Student Performance e retorna um único DataFrame.

    Args:
        uci_id: ID do dataset UCI para `fetch_ucirepo`.

    Returns:
        DataFrame bruto contendo features e targets.
    """
    student_performance = fetch_ucirepo(id=uci_id)
    X = student_performance.data.features
    y = student_performance.data.targets
    df = pd.concat([X, y], axis=1)
    return df

