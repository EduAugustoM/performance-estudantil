# Documentação Técnica: Student Performance Dashboard

## Resumo Executivo

O **Student Performance Dashboard** é uma aplicação web interativa desenvolvida em Python com o framework Streamlit, destinada à análise e monitoramento do desempenho acadêmico de estudantes. O sistema utiliza o conjunto de dados *Student Performance* do repositório UCI Machine Learning (identificador 320), submetendo-o a um pipeline de dados que inclui carregamento, limpeza, engenharia de features, segmentação por clustering e modelagem preditiva. A interface oferece múltiplas vistas analíticas (visão geral, desempenho, segmentação, detecção de risco e insights educacionais) e suporte à decisão por meio de alertas de risco e recomendações de intervenção.

O presente documento descreve a arquitetura do aplicativo, o fluxo de dados, as responsabilidades de cada módulo e a organização das pastas do projeto, em linguagem formal e adequada a publicação técnica.

---

## 1. Visão Geral da Arquitetura

A aplicação segue uma arquitetura em camadas, separando claramente: (i) ponto de entrada e orquestração (`app.py`); (ii) pipeline de dados e modelagem (`src/`); (iii) construção de visualizações e páginas (`dashboards/`); e (iv) utilitários reutilizáveis (`utils/`). O fluxo de execução é linear: carregamento do dataset → limpeza → engenharia de features → segmentação (K-Means) → treinamento do modelo de aprovação (Random Forest) → aplicação de probabilidade de reprovação e flag de risco → exibição nas páginas do dashboard, com filtros globais aplicados sobre o conjunto processado.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              app.py (entrypoint)                            │
│  set_page_config → _build_dataset() → render_filter_panel() → page routing  │
└─────────────────────────────────────────────────────────────────────────────┘
                                        │
         ┌──────────────────────────────┼──────────────────────────────┐
         ▼                              ▼                              ▼
┌─────────────────┐          ┌─────────────────┐          ┌─────────────────┐
│ src/            │          │ dashboards/      │          │ utils/           │
│ data_loader     │          │ overview        │          │ filters          │
│ data_processing │          │ performance     │          │ metrics          │
│ feature_eng.    │          │ segmentation    │          │ charts           │
│ segmentation   │          │ risk_analysis   │          │ recommendations  │
│ modeling        │          │ insights        │          └─────────────────┘
│ eda_analysis    │          │ student_profile │
└─────────────────┘          └─────────────────┘
```

---

## 2. Estrutura do Projeto e Responsabilidades

### 2.1 Raiz do Projeto

- **`app.py`** — Ponto de entrada da aplicação. Configura a página Streamlit (título, layout largo), invoca `_build_dataset()` para obter o DataFrame enriquecido e o resultado do modelo, renderiza o painel de filtros globais na barra lateral, exibe um alerta de quantidade de alunos em risco e encaminha a navegação para uma das páginas: Overview, Student Performance (com sub-opções Performance Dashboard e Student Profile), Student Segmentation, Risk Detection e Educational Insights. O treinamento do modelo é cacheado via `@st.cache_resource` para evitar retreinamento a cada interação.
- **`requirements.txt`** — Declara as dependências: `streamlit`, `pandas`, `numpy`, `plotly`, `ucimlrepo`, `scikit-learn`, em versões mínimas especificadas.

### 2.2 Pacote `src/` (Pipeline de Dados e Análise)

Contém a lógica de negócio associada aos dados e ao modelo, sem dependência direta da interface Streamlit (exceto o cache em `data_loader`).

- **`data_loader.py`** — Responsável exclusivamente pela obtenção dos dados brutos. Utiliza `ucimlrepo.fetch_ucirepo(id=320)` para buscar o dataset UCI Student Performance, concatena features e targets em um único DataFrame e retorna-o. O resultado é cacheado com `@st.cache_data` (TTL 24 h) para reduzir chamadas ao repositório.
- **`data_processing.py`** — Transforma o DataFrame bruto em um conjunto pronto para análise. Inclui: padronização de nomes de colunas em snake_case minúsculo; coerção de colunas numéricas conhecidas (g1, g2, g3, absences, studytime, failures); preenchimento de valores ausentes (mediana para numéricos, moda ou "unknown" para categóricos); remoção de duplicatas; inserção de um identificador estável `student_id`; e substituição de infinitos por NaN com novo preenchimento. Não realiza visualização nem decisões de interface.
- **`feature_engineering.py`** — Adiciona indicadores analíticos e estrutura escolar simulada. Calcula `final_grade` (alias de G3), `average_grade` (média de G1, G2, G3), `approved` (final_grade ≥ 10), `attendance_rate` (derivada de absences), `risk_index` (regra: altas faltas e baixa média, com quantis 0,75 e 0,25). Simula colunas `school`, `grade_level` e `shift` com amostragem aleatória (seed fixa) para permitir filtros e agregações por unidade escolar, nível e turno.
- **`segmentation.py`** — Realiza segmentação de estudantes por K-Means sobre as colunas G1, G2, G3 e absences. Padroniza as features com `StandardScaler`, ajusta o modelo com três clusters e atribui rótulos interpretáveis (High performance, Medium performance, At-risk) com base em um score que combina média das notas e penalização por faltas. Retorna um `SegmentationResult` (DataFrame com colunas `cluster` e `cluster_label`, modelo, scaler e tabela resumo por cluster).
- **`modeling.py`** — Treina um classificador Random Forest para prever a variável binária `approved`. Utiliza holdout (80/20), estratificação quando possível, e produz métricas (acurácia e ROC-AUC quando aplicável) e importância das features. Expõe `add_failure_probability` (probabilidade de reprovação) e `add_risk_flag` (indicador booleano para probabilidade acima de um limiar, por padrão 0,6). O resultado do treino é encapsulado em `ApprovalModelResult` (modelo, colunas de entrada, métricas, DataFrame de importância).
- **`eda_analysis.py`** — Funções reutilizáveis de análise exploratória: matriz de correlação para colunas numéricas; distribuições longas de notas (G1, G2, G3); tabela absences vs nota alvo; agregações de desempenho por gênero e por escola. Não contém código de plotagem; a visualização fica a cargo dos módulos em `dashboards/`.

### 2.3 Pacote `utils/` (Componentes Compartilhados da Interface)

- **`filters.py`** — Centraliza o painel de filtros da barra lateral. Oferece multiselect para escola, nível de ensino, gênero e tempo de estudo, e um slider para o intervalo de faltas. Retorna o DataFrame filtrado e um objeto `FilterState` com os valores selecionados, garantindo consistência entre todas as páginas.
- **`metrics.py`** — Cálculos de KPIs: total de estudantes, taxa de aprovação, nota média, quantidade de alunos de alto risco (risk_index), média de faltas. Usado principalmente na página Overview para métricas e deltas em relação ao conjunto completo.
- **`charts.py`** — Construtores de gráficos Plotly Express: distribuição de estudantes por escola, por nível de ensino, e histograma da nota final. Padroniza margens e títulos para uniformidade visual.
- **`recommendations.py`** — Camada de suporte à decisão baseada em regras. Para cada estudante (ou apenas os de risco), gera recomendações textuais a partir de limiares (ex.: faltas ≥ 10, studytime ≤ 2, failures ≥ 2, nota média ≤ 10). A função `add_recommendations` adiciona uma coluna de texto ao DataFrame para os alunos sinalizados como risco.

### 2.4 Pacote `dashboards/` (Páginas da Aplicação)

Cada módulo exporta uma função `render_*` que recebe o DataFrame (já filtrado) e, quando aplicável, dados adicionais (ex.: importância de features).

- **`overview.py`** — Página “Overview”. Apresenta cinco KPIs (total de alunos, nota média, taxa de aprovação, alunos de alto risco, média de faltas) com delta em relação ao conjunto total; gráficos de barras por escola e por nível; histograma da nota final.
- **`performance.py`** — Página “Student Performance” (Performance Dashboard). Exibe mapa de calor de correlação numérica; dispersão faltas vs nota final; boxplot da nota final por gênero; gráfico de linha da evolução média das notas (G1 → G2 → G3).
- **`insights.py`** — Página “Educational Insights”. Mostra tabela dos fatores mais correlacionados com a nota final; mapa de calor de correlação; scatter study time vs nota final (opcionalmente por escola); scatter faltas vs nota final com linha de tendência (polyfit).
- **`risk_analysis.py`** — Página “Risk Detection”. Permite ajustar o limiar de probabilidade de reprovação; exibe métricas (total, em risco, probabilidade média, limiar); tabela dos alunos em risco com recomendações; botão de download CSV; histograma da distribuição da probabilidade de reprovação; gráfico de barras da importância das features do modelo.
- **`segmentation.py`** — Página “Student Segmentation”. Scatter G1 vs G3 colorido por cluster; distribuição por rótulo de cluster; gráfico de barras agrupadas comparando médias de G1, G2, G3 e faltas por cluster.
- **`student_profile.py`** — Página “Student Profile”. Selector de estudante por `student_id`; métricas (ID, nota final, probabilidade de reprovação, cluster, faltas); evolução das notas G1–G2–G3 em linha; painel JSON com atributos do estudante (escola, nível, turno, gênero, studytime, failures, attendance_rate, approved, risk_prediction).

---

## 3. Fluxo de Dados Principal

1. **Carregamento** — `load_student_performance_dataset(320)` retorna o DataFrame bruto (cacheado).
2. **Limpeza** — `clean_student_dataset(df_raw)` padroniza colunas, trata missings e duplicatas, adiciona `student_id`.
3. **Features** — `add_analytical_features(df_clean)` adiciona nota final, média, approved, attendance_rate, risk_index, school, grade_level, shift.
4. **Segmentação** — `segment_students_kmeans(df_feat, n_clusters=3)` adiciona `cluster` e `cluster_label`.
5. **Modelagem** — `train_approval_model(df_seg)` treina o Random Forest (cacheado); `add_failure_probability` e `add_risk_flag` completam o DataFrame com probabilidade de reprovação e flag de risco.
6. **Filtros** — `render_filter_panel(df_all)` retorna `(df_filtered, FilterState)`; todas as páginas usam `df_filtered`.
7. **Navegação** — O rádio na sidebar seleciona a página; a função `render_*` correspondente é chamada com `df_filtered` (e, no caso de Risk Detection, com `feature_importance`).

---

## 4. Considerações Técnicas e Limitações

- **Dados simulados**: As colunas `school`, `grade_level` e `shift` são geradas aleatoriamente; não refletem uma estrutura escolar real. Em produção, seriam substituídas por dados reais.
- **Identificador**: O `student_id` é um índice sequencial; em cenários reais deve vir de um sistema de matrícula.
- **Modelo e threshold**: O limiar de risco (0,6) é fixo no pipeline inicial e ajustável apenas na página Risk Detection para visualização; a flag global no topo do app usa 0,6. A calibração do limiar deve considerar custos de intervenção e impacto.
- **Edge cases**: Datasets sem colunas esperadas (g1, g2, g3, absences, approved, etc.) disparam `ValueError` nas funções de `src/` e `utils/`; as páginas em `dashboards/` verificam presença de colunas e exibem mensagens informativas ou de erro quando necessário.
- **Performance**: O cache de dados e do modelo evita reprocessamento a cada interação; filtros e gráficos operam em cima do DataFrame já em memória.

---

## 5. Dependências e Execução

As dependências estão listadas em `requirements.txt`. A aplicação é executada a partir da raiz do projeto com:

```bash
streamlit run app.py
```

Não é necessário ativar um ambiente virtual específico (.venv) para leitura desta documentação; a execução prática pode utilizar o ambiente que contenha as bibliotecas indicadas.

---

## 6. Conclusão

O Student Performance Dashboard constitui um sistema de analytics educacional modular, com separação clara entre ingestão e preparação de dados (`src/`), modelagem e segmentação (`src/`), componentes de UI reutilizáveis (`utils/`) e páginas de dashboard (`dashboards/`). A documentação aqui apresentada descreve o propósito, o fluxo de execução e a função de cada pasta e módulo, servindo como referência formal para manutenção, extensão ou publicação em contexto técnico ou acadêmico.
