"""Página de documentação do projeto: informações das variáveis do dataset."""

from __future__ import annotations

import streamlit as st


def render_documentation(_df=None) -> None:
    """Renderiza a página de Documentação com Additional Variable Information.

    Lista e descreve cada coluna do dataset (UCI Student Performance, id=320)
    e as variáveis derivadas pelo pipeline do projeto.
    """
    st.title("Documentação do dataset")
    st.caption("Student Performance — UCI Machine Learning Repository (id=320)")
    st.markdown(
        "Este dataset aborda o desempenho de estudantes do ensino secundário de duas escolas "
        "portuguesas. Os atributos incluem notas, dados demográficos, fatores sociais e escolares, "
        "coletados por boletins e questionários. No pipeline deste projeto, os nomes das colunas "
        "são padronizados em **snake_case** minúsculo (ex.: `G1` → `g1`, `Medu` → `medu`)."
    )
    st.divider()

    # --- Variáveis originais (Additional Variable Information) ---
    st.subheader("Variáveis originais do dataset UCI")

    variables = [
        ("school", "Escola do estudante", "Categórica (binária)", "`GP` (Gabriel Pereira) ou `MS` (Mousinho da Silveira). No pipeline, esta coluna é **substituída** pela escola simulada (Escola A–D); ver variáveis derivadas."),
        ("sex", "Sexo do estudante", "Binária", "`F` (feminino) ou `M` (masculino)."),
        ("age", "Idade do estudante", "Numérica (inteira)", "De 15 a 22 anos."),
        ("address", "Tipo de endereço (casa)", "Categórica (binária)", "`U` (urbano) ou `R` (rural)."),
        ("famsize", "Tamanho da família", "Categórica (binária)", "`LE3` (menor ou igual a 3) ou `GT3` (maior que 3)."),
        ("pstatus", "Situação de coabitação dos pais", "Categórica (binária)", "`T` (vivem juntos) ou `A` (separados)."),
        ("medu", "Escolaridade da mãe", "Numérica (ordinal)", "0 = nenhuma; 1 = ensino primário (4º ano); 2 = 5º a 9º ano; 3 = ensino secundário; 4 = ensino superior."),
        ("fedu", "Escolaridade do pai", "Numérica (ordinal)", "0 = nenhuma; 1 = ensino primário (4º ano); 2 = 5º a 9º ano; 3 = ensino secundário; 4 = ensino superior."),
        ("mjob", "Profissão da mãe", "Nominal", "`teacher`, `health` (saúde), `services` (ex.: administrativo/polícia), `at_home`, `other`."),
        ("fjob", "Profissão do pai", "Nominal", "`teacher`, `health`, `services`, `at_home`, `other`."),
        ("reason", "Motivo de escolha da escola", "Nominal", "`home` (perto de casa), `reputation`, `course` (preferência pelo curso), `other`."),
        ("guardian", "Responsável pelo estudante", "Nominal", "`mother`, `father`, `other`."),
        ("traveltime", "Tempo casa–escola", "Numérica (ordinal)", "1 = &lt;15 min; 2 = 15–30 min; 3 = 30 min–1 h; 4 = &gt;1 h."),
        ("studytime", "Tempo de estudo semanal", "Numérica (ordinal)", "1 = &lt;2 h; 2 = 2–5 h; 3 = 5–10 h; 4 = &gt;10 h."),
        ("failures", "Número de reprovações anteriores", "Numérica", "Número de reprovações em anos anteriores (ex.: 1, 2, 3; valores maiores podem ser codificados como 4)."),
        ("schoolsup", "Apoio educacional extra da escola", "Binária", "`yes` ou `no`."),
        ("famsup", "Apoio educacional da família", "Binária", "`yes` ou `no`."),
        ("paid", "Aulas pagas na disciplina (Matemática ou Português)", "Binária", "`yes` ou `no`."),
        ("activities", "Atividades extracurriculares", "Binária", "`yes` ou `no`."),
        ("nursery", "Frequência à educação infantil", "Binária", "`yes` ou `no`."),
        ("higher", "Pretende cursar ensino superior", "Binária", "`yes` ou `no`."),
        ("internet", "Acesso à internet em casa", "Binária", "`yes` ou `no`."),
        ("romantic", "Relacionamento amoroso", "Binária", "`yes` ou `no`."),
        ("famrel", "Qualidade das relações familiares", "Numérica (escala 1–5)", "1 = muito ruim a 5 = excelente."),
        ("freetime", "Tempo livre após a escola", "Numérica (escala 1–5)", "1 = muito baixo a 5 = muito alto."),
        ("goout", "Sair com amigos", "Numérica (escala 1–5)", "1 = muito baixo a 5 = muito alto."),
        ("dalc", "Consumo de álcool em dias de semana", "Numérica (escala 1–5)", "1 = muito baixo a 5 = muito alto."),
        ("walc", "Consumo de álcool no fim de semana", "Numérica (escala 1–5)", "1 = muito baixo a 5 = muito alto."),
        ("health", "Estado de saúde atual", "Numérica (escala 1–5)", "1 = muito ruim a 5 = muito bom."),
        ("absences", "Número de faltas escolares", "Numérica", "De 0 a 93 (número de ausências)."),
        ("g1", "Nota do 1º período", "Numérica", "0 a 20 (nota da disciplina no 1º período)."),
        ("g2", "Nota do 2º período", "Numérica", "0 a 20 (nota da disciplina no 2º período)."),
        ("g3", "Nota final (3º período)", "Numérica (alvo)", "0 a 20 (nota final no 3º período; variável alvo típica)."),
    ]

    for col, name_pt, typ, desc in variables:
        with st.expander(f"**{col}** — {name_pt}", expanded=False):
            st.markdown(f"**Tipo:** {typ}")
            st.markdown(f"**Descrição / Valores:** {desc}")

    st.divider()
    st.subheader("Variáveis derivadas (pipeline do projeto)")

    derived = [
        ("student_id", "Identificador do estudante", "Adicionado na limpeza: índice sequencial (1, 2, …) para referência estável."),
        ("final_grade", "Nota final", "Alias de `g3`; usada de forma consistente nos dashboards."),
        ("average_grade", "Média das notas", "Média aritmética de `g1`, `g2` e `g3`."),
        ("approved", "Aprovação", "Booleano: `True` se `final_grade` ≥ 10, caso contrário `False`."),
        ("attendance_rate", "Taxa de presença", "Derivada de `absences`: 1 − (absences / max_absences), limitada entre 0 e 1."),
        ("risk_index", "Índice de risco (regras)", "Booleano: muitas faltas (≥ quantil 0,75) e nota média baixa (≤ quantil 0,25)."),
        ("school", "Escola (simulada)", "**Simulada**: uma de quatro opções (Escola A, B, C, D) para filtros; não corresponde ao `school` original UCI após engenharia de features."),
        ("grade_level", "Nível de ensino (simulado)", "**Simulado**: Nível 1, Nível 2 ou Nível 3, para agregações e filtros."),
        ("shift", "Turno (simulado)", "**Simulado**: Manhã ou Tarde, para filtros."),
        ("cluster", "Cluster (K-Means)", "Rótulo numérico do cluster (0, 1, 2) da segmentação por K-Means em `g1`, `g2`, `g3` e `absences`."),
        ("cluster_label", "Rótulo do cluster", "Interpretação: *High performance*, *Medium performance* ou *At-risk*."),
        ("failure_probability", "Probabilidade de reprovação", "Saída do modelo Random Forest: probabilidade estimada de não aprovação (0–1)."),
        ("risk_prediction", "Previsão de risco", "Booleano: `True` se `failure_probability` &gt; limiar (padrão 0,6), usado para alertas."),
    ]

    for col, name_pt, desc in derived:
        with st.expander(f"**{col}** — {name_pt}", expanded=False):
            st.markdown(desc)

    st.divider()
    st.markdown(
        "**Referência:** [UCI Machine Learning Repository — Student Performance (id=320)](https://archive.ics.uci.edu/dataset/320/student+performance). "
        "Cortez & Silva (2008), *Using data mining to predict secondary school student performance*."
    )
