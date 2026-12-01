# F1 Dashboard

[![CI](https://github.com/frcdouglas/projeto_f1/actions/workflows/ci.yml/badge.svg)](https://github.com/frcdouglas/projeto_f1/actions/workflows/ci.yml)

Dashboard interativo multipágina de Fórmula 1 desenvolvido com **Streamlit**, utilizando dados oficiais da API aberta **OpenF1** para apresentar o resumo da última corrida, o panorama completo da temporada e as voltas mais rápidas por Grande Prêmio.

Este projeto foi estruturado seguindo rigorosos padrões de engenharia de software: arquitetura em camadas (`src/` layout), validação estrita com Pydantic v2, testes unitários automatizados com cobertura ≥ 50%, linting com Ruff, CI no GitHub Actions e documentação via MkDocs Material.

---

## 🧭 Páginas do Dashboard

1. **🏁 Última Corrida:**
   * Banner com identificação do Grande Prêmio, circuito, bandeira e data.
   * Pódio visual com os 3 primeiros colocados.
   * Destaques da corrida: volta mais rápida, maior velocidade, pitstop mais rápido e maior ganho de posições em relação à largada.
   * Tabela completa de classificação (posição, piloto, nacionalidade com bandeira, equipe, largada, posições ganhas, tempo/diferença, pontos e situação — `Finalizou`, `DNF`, `DNS`, `DSQ`).
   * Tabela Top 5 da classificação do campeonato de pilotos.
2. **🏆 Resumo da Temporada:**
   * KPIs: corridas realizadas/previstas, corridas sprint, vencedores diferentes e pontos do líder.
   * Gráfico de barras horizontal com a pontuação dos pilotos exibindo sigla abreviada e bandeira da nacionalidade (colorido pela equipe oficial).
   * Tabela de Grandes Prêmios e vencedores (GP, data, vencedor, nacionalidade e equipe).
3. **⚡ Voltas Mais Rápidas:**
   * Contabiliza exclusivamente Grandes Prêmios oficiais (exclui testes de pré-temporada, sprints e eventos cancelados).
   * Resumo destacando quem obteve o maior número de voltas mais rápidas na temporada.
   * Filtro configurável de sessões (**GP (Corrida)** por padrão, com opção de incluir **Classificação** e **Treino Livre**) e tabela com GP, piloto, nacionalidade, equipe e tempo de volta.

---

## 🚀 Tecnologias

* **Python 3.14** (fixado em `.python-version`)
* **Streamlit** — Interface web multipágina (`st.navigation`) com gráficos Vega-Lite
* **Pydantic v2** — Validação e modelagem estrita dos payloads da OpenF1
* **HTTPX** — Cliente HTTP resiliente com controle de rate limit e retry para `429`
* **Pandas** — Preparação tabular de classificações e gráficos
* **Poetry** — Gerenciador de dependências com ambiente isolado em `.venv`
* **Pytest & Pytest-Cov** — Suíte de testes unitários com meta de cobertura ≥ 50%
* **Ruff** — Linter e formatador único de alta performance
* **MkDocs Material** — Documentação técnica estruturada

---

## 📁 Estrutura do Projeto

```text
projeto_F1/
├── .github/
│   ├── actions/setup-poetry-env/ # Action composta de setup Python/Poetry + cache
│   └── workflows/ci.yml          # Pipeline de CI (Ruff, Pytest e MkDocs)
├── .python-version               # Versão do Python fixada
├── pyproject.toml                # Configurações do Poetry, Taskipy, Ruff e Pytest
├── mkdocs.yml                    # Configuração da documentação MkDocs Material
├── docs/                         # Documentação técnica navegável
├── src/
│   └── projeto_f1/
│       ├── dashboard.py          # Entry point multipágina Streamlit
│       ├── domain/               # Modelos Pydantic v2 (eventos, resultados e analytics)
│       ├── ingestion/            # Cliente HTTP OpenF1 resiliente
│       ├── processing/           # Regras de negócio (corrida, temporada e voltas rápidas)
│       ├── ui/                   # Páginas, estilos, builders e loaders em cache
│       └── utils/                # Configurações, logger e registro de nacionalidades
└── tests/
    ├── conftest.py
    └── unit/                     # Suíte de testes unitários
```

---

## 📦 Instalação

Instale todas as dependências no ambiente virtual isolado:

```bash
poetry install
```

---

## 🖥️ Execução

Para iniciar o dashboard Streamlit localmente:

```bash
poetry run streamlit run src/projeto_f1/dashboard.py
```

Acesse em seu navegador no endereço: `http://localhost:8501`.

---

## 🧪 Testes Automatizados e Cobertura

Executar todos os testes unitários com medição de cobertura mínima de 50%:

```bash
poetry run pytest
```

---

## 🔍 Linting e Formatação

Verificar regras de código com o Ruff:

```bash
poetry run ruff check .
```

Aplicar correções automáticas e formatar o código:

```bash
poetry run ruff check . --fix
poetry run ruff format .
```

---

## 📚 Documentação (MkDocs)

Servir a documentação localmente:

```bash
poetry run mkdocs serve
```

Gerar a build estática da documentação:

```bash
poetry run mkdocs build
```

---

## ⚙️ Integração Contínua (GitHub Actions)

O pipeline de CI está definido em `.github/workflows/ci.yml` (reutilizando a action composta `.github/actions/setup-poetry-env`) e executa automaticamente em `push` e `pull_request` nas branches `main` e `dev`, além de disparo manual (`workflow_dispatch`):

* **Lint, Format & Lockfile:** valida `poetry check --lock`, `ruff check .` (com anotações no GitHub) e `ruff format . --check`.
* **Tests & Coverage:** executa `pytest` exigindo cobertura mínima de 50% em `src/projeto_f1` e publica o relatório (`htmlcov/` e `coverage.xml`) como artefato.
* **Docs Build (MkDocs):** valida a build estática da documentação com `mkdocs build --strict`.
