# Desenvolvimento & CI

Este guia reúne o passo a passo para configurar o ambiente local, executar verificações de qualidade, rodar testes automatizados e entender o funcionamento da pipeline de Integração Contínua no GitHub Actions.

---

## Pré-requisitos e Instalação

* **Python:** `>=3.12,<4.0` (versão de referência fixada em `.python-version`: `3.14.7`).
* **Poetry:** `2.x` com ambiente virtual isolado na raiz do projeto (`.venv`, definido em `poetry.toml`).

```bash
git clone https://github.com/frcdouglas/projeto_f1.git
cd projeto_f1
poetry install
```

!!! note "Regra de Isolamento"
    Todos os comandos de desenvolvimento devem ser executados com `poetry run` para garantir uso exclusivo das dependências do `.venv` do projeto.

---

## Comandos do Dia a Dia

=== "Atalhos Taskipy (Recomendado)"

    ```bash
    # Iniciar o dashboard Streamlit (http://localhost:8501)
    poetry run task run

    # Executar testes unitários com relatório de cobertura
    poetry run task test

    # Verificar regras de linting com Ruff
    poetry run task lint

    # Formatar todo o código com Ruff
    poetry run task format

    # Servir a documentação MkDocs localmente
    poetry run task docs

    # Gerar build estática da documentação em site/
    poetry run task docs-build
    ```

=== "Comandos Diretos (Poetry)"

    ```bash
    # Iniciar o dashboard Streamlit
    poetry run streamlit run src/projeto_f1/dashboard.py

    # Executar testes com cobertura mínima de 50%
    poetry run pytest

    # Verificar linter e formatação sem alterar arquivos
    poetry run ruff check .
    poetry run ruff format . --check --diff

    # Validar integridade do poetry.lock
    poetry check --lock

    # Validar build estrita da documentação
    poetry run mkdocs build --strict
    ```

---

## Qualidade de Código e Testes

### Ruff (Linter & Formatador)
Configurado em `pyproject.toml` (`line-length = 88`, `target-version = "py312"`, aspas duplas), ativando os conjuntos de regras `E`, `W`, `F`, `I` (isort), `B` (bugbear), `UP` (pyupgrade) e `SIM` (simplify).

### Pytest & Cobertura
Configurado em `[tool.pytest.ini_options]`:

* `testpaths = ["tests"]` e `pythonpath = ["src"]`
* Cobertura medida sobre `src/projeto_f1` com `--cov-fail-under=50`
* Relatórios gerados automaticamente no terminal (`term-missing`) e em HTML (`htmlcov/`)

---

## Integração Contínua (GitHub Actions)

A pipeline de CI está definida em `.github/workflows/ci.yml` e reutiliza a action composta `.github/actions/setup-poetry-env/action.yml`.

```mermaid
flowchart TD
    TRIG["Trigger: push / pull_request (main, dev)<br/>ou workflow_dispatch"] --> Q["Job: quality<br/>(Lint, Format & Lockfile)"]
    TRIG --> T["Job: test<br/>(Tests & Coverage)"]
    TRIG --> D["Job: docs<br/>(Docs Build MkDocs)"]

    Q --> Q1["poetry check --lock<br/>ruff check --output-format=github<br/>ruff format --check --diff"]
    T --> T1["poetry run pytest --cov-report=xml<br/>Upload artifact: coverage-report"]
    D --> D1["poetry run mkdocs build --strict"]
```

### Características Principais

| Recurso | Configuração |
| :--- | :--- |
| **Gatilhos (`on`)** | `push` e `pull_request` nas branches `main` e `dev`, além de `workflow_dispatch` |
| **Permissões** | Princípio do menor privilégio (`contents: read`) |
| **Concorrência** | Cancela execuções redundantes em PRs e `dev`; nunca cancela execuções na `main` |
| **Setup & Cache** | Action composta `./.github/actions/setup-poetry-env` lê `.python-version`, instala Poetry `2.5.2` via `pipx` e faz cache do `.venv` por OS + Python + Poetry + hash do `poetry.lock` |
| **Artefatos** | Relatórios `htmlcov/` e `coverage.xml` publicados por 14 dias via `actions/upload-artifact@v7` |
