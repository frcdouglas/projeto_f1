# F1 Dashboard

[![CI](https://github.com/frcdouglas/projeto_f1/actions/workflows/ci.yml/badge.svg)](https://github.com/frcdouglas/projeto_f1/actions/workflows/ci.yml)

Dashboard interativo de Fórmula 1 desenvolvido com **Streamlit**, exibindo o **Top 5 voltas mais rápidas por circuito** utilizando dados da API aberta **OpenF1**.

Este projeto foi estruturado seguindo rigorosos padrões de engenharia de software: arquitetura em camadas (`src/` layout), validação estrita com Pydantic v2, testes unitários automatizados com cobertura $\ge 50\%$, linting com Ruff e documentação gerada via MkDocs Material.

---

## 🚀 Tecnologias

* **Python 3.14** (fixado em `.python-version`)
* **Streamlit** — Interface web interativa e fluida
* **Pydantic v2** — Validação e modelagem estrita de dados
* **HTTPX** — Cliente HTTP resiliente para consumo da API OpenF1
* **Pandas** — Manipulação e agregação de dados tabulares e gráficos
* **Poetry** — Gerenciador de dependências com ambiente isolado em `.venv`
* **Pytest & Pytest-Cov** — Suíte de testes unitários com meta de cobertura $\ge 50\%$
* **Ruff** — Linter e formatador de código único e de alta performance
* **MkDocs Material** — Documentação técnica estruturada

---

## 📁 Estrutura do Projeto

O código-fonte segue a arquitetura em camadas desacoplada:

```text
projeto_F1/
├── .python-version               # Versão do Python fixada pelo pyenv
├── pyproject.toml                # Configurações do Poetry, Ruff e Pytest
├── mkdocs.yml                    # Configuração da documentação MkDocs Material
├── README.md                     # Apresentação do projeto e instruções
├── docs/                         # Documentação técnica navegável
│   ├── index.md
│   ├── arquitetura.md
│   ├── api_openf1.md
│   └── desenvolvimento.md
├── src/
│   └── projeto_f1/
│       ├── __init__.py
│       ├── dashboard.py          # Aplicação Streamlit (Entry Point)
│       ├── domain/               # Modelos Pydantic v2 e entidades
│       │   ├── __init__.py
│       │   ├── meeting.py
│       │   ├── session.py
│       │   ├── driver.py
│       │   └── lap.py
│       ├── ingestion/            # Clientes HTTP e integração com a OpenF1
│       │   ├── __init__.py
│       │   ├── client.py
│       │   └── exceptions.py
│       ├── processing/           # Regras de negócio, filtros e ranking
│       │   ├── __init__.py
│       │   ├── filters.py
│       │   ├── ranking.py
│       │   └── formatters.py
│       └── utils/                # Configurações globais, constantes e logger
│           ├── __init__.py
│           ├── config.py
│           └── logger.py
└── tests/
    ├── __init__.py
    ├── conftest.py               # Fixtures de payloads e dados de mock
    └── unit/
        ├── __init__.py
        ├── test_domain_models.py
        ├── test_openf1_client.py
        ├── test_lap_processing.py
        └── test_formatters.py
```

---

## ⚙️ Regras de Negócio e Funcionamento

1. **Seleção de Pista e Ano:** O usuário escolhe a temporada (`2024`, `2023`) e o Grande Prêmio desejado.
2. **Seleção da Sessão:** A aplicação consulta as sessões de pista disponíveis (`Qualifying`, `Race`, `Sprint`, `Practice`).
3. **Coleta e Saneamento de Voltas:**
   * Consulta todas as voltas registradas na sessão.
   * Descarta voltas de saída dos boxes (`is_pit_out_lap == True`).
   * Descarta voltas sem tempo registrado ou canceladas (`lap_duration is None` ou `<= 0`).
4. **Enriquecimento com Dados dos Pilotos:** Associa o número do piloto aos seus dados cadastrais (nome completo, sigla oficial, escuderia e cor oficial normalizada).
5. **Ranking Top 5:** Ordena as voltas por tempo de duração de forma ascendente e exibe as 5 melhores no padrão `M:SS.mmm` com detalhamento por setor (`S1`, `S2`, `S3`) e velocidade do *Speed Trap*.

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
