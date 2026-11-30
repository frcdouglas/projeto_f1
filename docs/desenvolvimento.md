# Guia de Desenvolvimento

Este guia documenta o passo a passo para configuração do ambiente de desenvolvimento, execução do linter, suíte de testes e inicialização do dashboard.

---

## 🛠️ Pré-requisitos

- **Python:** Versão 3.12 ou superior (fixada via `.python-version`).
- **Poetry:** Gerenciador de dependências e ambientes virtuais.

---

## 📦 Instalação do Ambiente

1. Clone o repositório ou navegue até o diretório raiz:
   ```bash
   cd projeto_F1
   ```

2. Instale as dependências de produção e desenvolvimento no ambiente isolado (`.venv`):
   ```bash
   poetry install
   ```

---

## 🏎️ Execução do Dashboard

Inicie a aplicação Streamlit com hot-reload ativo:

```bash
poetry run streamlit run src/projeto_f1/dashboard.py
```

A aplicação estará acessível no navegador pelo endereço `http://localhost:8501`.

---

## 🔍 Qualidade de Código (Ruff)

Para verificar o código contra as regras de linting configuradas:

```bash
poetry run ruff check .
```

Para aplicar automaticamente as correções sugeridas:

```bash
poetry run ruff check . --fix
```

Para formatar o código:

```bash
poetry run ruff format .
```

---

## 🧪 Suíte de Testes e Cobertura (Pytest)

Executar os testes unitários e verificar o relatório de cobertura de código:

```bash
poetry run pytest
```

> **Critério de Aceitação:** A cobertura sobre `src/projeto_f1` deve ser de no mínimo **50%** (`--cov-fail-under=50`).

---

## 📚 Documentação (MkDocs Material)

Para servir a documentação localmente com hot-reload:

```bash
poetry run mkdocs serve
```

Para gerar a build estática da documentação (pasta `site/`):

```bash
poetry run mkdocs build
```
