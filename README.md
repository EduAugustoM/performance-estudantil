# Student Performance Dashboard

Dashboard web interativo para análise e monitoramento do desempenho acadêmico de estudantes. Desenvolvido em **Python** com **Streamlit**, utiliza o dataset [Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) do repositório UCI Machine Learning, com pipeline de dados (carregamento, limpeza, engenharia de features), segmentação por clustering (K-Means) e modelagem preditiva (Random Forest) para detecção de risco de reprovação.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

<p align="center">
  <img src="images/cover_app.png" alt="Visão do Student Performance Dashboard" width="800"/>
</p>

**Desenvolvido por [Eduardo Augusto](https://github.com/eduaugustom)**

---

## Funcionalidades

- **Visão geral** — KPIs (total de alunos, nota média, taxa de aprovação, alunos em risco, média de faltas) e gráficos por escola e nível
- **Desempenho** — Mapa de calor de correlação, dispersão faltas vs nota final, evolução das notas (G1 → G2 → G3), perfil do estudante
- **Segmentação** — Clusters K-Means (alto desempenho, médio, em risco) com visualizações por cluster
- **Detecção de risco** — Probabilidade de reprovação (Random Forest), limiar ajustável, tabela de alunos em risco com recomendações e exportação CSV
- **Insights educacionais** — Fatores correlacionados com a nota final, scatter plots e tendências
- **Documentação** — Documentação técnica integrada ao app
- **Filtros globais** — Escola, nível, gênero, tempo de estudo e intervalo de faltas; exportação do dataset filtrado em CSV

---

## Pré-requisitos

- Python 3.10 ou superior
- pip

---

## Instalação

1. **Clone o repositório**

```bash
git clone https://github.com/EduAugustoM/performance-estudantil.git
cd performance-estudantil
```

2. **Crie e ative um ambiente virtual (recomendado)**

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# ou: .venv\Scripts\activate  # Windows
```

3. **Instale as dependências**

```bash
pip install -r requirements.txt
```

---

## Execução

Na raiz do projeto:

```bash
streamlit run app.py
```

O app abrirá no navegador (geralmente em `http://localhost:8501`). Os dados são obtidos automaticamente via UCI ML Repository (id=320) e cacheados localmente.

---

## Deploy (Streamlit Community Cloud)

O projeto está pronto para deploy no [Streamlit Community Cloud](https://share.streamlit.io/). O repositório no GitHub é: [EduAugustoM/performance-estudantil](https://github.com/EduAugustoM/performance-estudantil).

### Como publicar

1. Acesse **[share.streamlit.io](https://share.streamlit.io/)** e faça login com sua conta GitHub.
2. Clique em **"New app"**.
3. Preencha:
   - **Repository**: `EduAugustoM/performance-estudantil`
   - **Branch**: `main`
   - **Main file path**: `app.py`
4. (Opcional) Em **"Advanced settings"** você pode escolher a versão do Python (o padrão é 3.12).
5. Clique em **"Deploy"**.

O Cloud usará o `requirements.txt` da raiz do repositório para instalar as dependências. Após o build, o app ficará disponível em uma URL como `https://seu-app.streamlit.app`.

---

## Estrutura do projeto

```
student-performance-dashboard/
├── app.py                 # Ponto de entrada Streamlit
├── requirements.txt       # Dependências Python
├── README.md
├── document.md            # Documentação técnica detalhada
├── src/                   # Pipeline de dados e modelagem
│   ├── data_loader.py     # Carregamento do dataset UCI
│   ├── data_processing.py # Limpeza e padronização
│   ├── feature_engineering.py  # Features analíticas (nota final, aprovação, risk_index, etc.)
│   ├── segmentation.py   # K-Means (3 clusters)
│   ├── modeling.py       # Random Forest para previsão de aprovação
│   └── eda_analysis.py   # Análise exploratória (correlação, distribuições)
├── dashboards/            # Páginas do app
│   ├── overview.py
│   ├── performance.py
│   ├── segmentation.py
│   ├── risk_analysis.py
│   ├── insights.py
│   ├── student_profile.py
│   └── documentation.py
└── utils/                 # Componentes compartilhados
    ├── filters.py        # Painel de filtros e estado
    ├── metrics.py        # KPIs
    ├── charts.py         # Gráficos Plotly
    └── recommendations.py # Recomendações para alunos em risco
```

---

## Dependências principais

| Pacote       | Versão mínima | Uso                    |
|-------------|---------------|------------------------|
| streamlit   | 1.31          | Interface web          |
| pandas      | 2.0           | Dados                  |
| numpy       | 1.24          | Cálculos               |
| plotly      | 5.18          | Gráficos interativos   |
| ucimlrepo   | 0.0.7         | Dataset UCI            |
| scikit-learn| 1.3           | Segmentação e modelo   |

---

## Dataset

O projeto usa o **Student Performance** (UCI ML Repository, id=320), com atributos como notas (G1, G2, G3), faltas, tempo de estudo, reprovações anteriores, gênero, idade, entre outros. As colunas `school`, `grade_level` e `shift` são simuladas para demonstração de filtros; em produção seriam substituídas por dados reais.

---

## Documentação

A documentação técnica completa (arquitetura, fluxo de dados, responsabilidades dos módulos e considerações técnicas) está em [document.md](document.md).

---

## Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

---

## Contribuição

1. Faça um fork do repositório
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas alterações (`git commit -m 'Adiciona nova funcionalidade'`)
4. Envie para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request
