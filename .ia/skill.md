---
name: python-project-standard
description: Guia de padronização rigoroso para inicialização, estruturação e manutenção de projetos Python com pyenv, Poetry, Ruff, pytest e MkDocs Material.
---

# Skill: Padronização de Projetos Python

Este documento define as diretrizes obrigatórias e acionáveis para inicializar, configurar e manter projetos Python profissionais. Qualquer agente de IA ou desenvolvedor atuando neste repositório deve seguir este fluxo sem desvios.

---

## 1. Objetivo e Gatilho

### Quando aplicar esta skill:
- **Criação de novos projetos:** Inicialização de uma nova base de código em Python do zero.
- **Auditoria e Adequação:** Refatoração de repositórios legados ou sem padronização prévia.
- **Manutenção contínua:** Adição de novas bibliotecas, criação de testes, refatoração de código e atualização de documentação.

---

## 2. Pré-requisitos e Verificação de Ambiente

Antes de executar qualquer comando de scaffolding, valide se os utilitários de sistema necessários estão instalados e funcionais.

```bash
# 1. Verificar instalação do pyenv
pyenv --version

# 2. Verificar instalação do Poetry
poetry --version
```

> **Atenção:** Caso algum utilitário não esteja instalado, a tarefa não deve prosseguir sem a instalação prévia da ferramenta no ambiente do sistema operacional.

---

## 3. Passo a Passo de Configuração

### 3.1. Definir e Fixar Versão do Python (`pyenv`)
Fixe a versão do Python no diretório raiz do projeto para garantir reprodutibilidade. Isso gera o arquivo `.python-version`.

```bash
# Exibir versões instaladas
pyenv versions

# Instalar a versão desejada caso não exista (exemplo: 3.12.2)
pyenv install 3.12.2 -s

# Fixar a versão local do projeto (.python-version)
pyenv local 3.12.2
```

---

### 3.2. Configurar e Inicializar o Gerenciador de Dependências (`Poetry`)
Garanta o isolamento do ambiente virtual dentro da pasta do projeto (`.venv`).

```bash
# Forçar criação do .venv local no projeto
poetry config virtualenvs.in-project true --local

# Inicializar o pyproject.toml de forma interativa ou não interativa
poetry init -n --name "projeto" --description "Projeto Python padronizado" --author "Dev Team" --python "^3.12"
```

---

### 3.3. Estruturação Canônica de Pastas
O projeto deve adotar obrigatoriamente a estrutura `src/` layout com os módulos principais em `src/projeto`, além dos diretórios de testes e documentação.

```bash
# Criar a árvore de diretórios
mkdir -p src/projeto tests docs
```

Crie os arquivos base:
- `src/projeto/__init__.py`
- `tests/__init__.py`
- `tests/test_main.py`
- `docs/index.md`

Exemplo de estrutura resultante:
```text
.
├── .python-version
├── pyproject.toml
├── mkdocs.yml
├── README.md
├── docs/
│   └── index.md
├── src/
│   └── projeto/
│       ├── __init__.py
│       └── core.py
└── tests/
    ├── __init__.py
    └── test_core.py
```

---

### 3.4. Instalar Dependências de Desenvolvimento
Adicione as ferramentas de qualidade, testes e documentação no grupo de desenvolvimento (`dev`).

```bash
poetry add --group dev ruff pytest pytest-cov mkdocs-material
```

Instale o ambiente completo:
```bash
poetry install
```

---

### 3.5. Configuração Integrada do `pyproject.toml`
O arquivo `pyproject.toml` é a fonte única da verdade para dependências, linters, formatadores e testes. Configure os blocos conforme abaixo:

```toml
[tool.poetry]
name = "projeto"
version = "0.1.0"
description = "Projeto Python padronizado"
authors = ["Dev Team <dev@example.com>"]
readme = "README.md"
packages = [{include = "projeto", from = "src"}]

[tool.poetry.dependencies]
python = "^3.12"

[tool.poetry.group.dev.dependencies]
ruff = "^0.4.0"
pytest = "^8.0.0"
pytest-cov = "^5.0.0"
mkdocs-material = "^9.5.0"

[build-system]
requires = ["poetry-core>=1.0.0"]
build-backend = "poetry.core.masonry.api"

# -------------------------------------------------------------
# Qualidade de Código: Ruff (Linter & Formatter)
# -------------------------------------------------------------
[tool.ruff]
line-length = 88
target-version = "py312"
src = ["src", "tests"]

[tool.ruff.lint]
select = [
    "E",   # pycodestyle erros
    "W",   # pycodestyle avisos
    "F",   # pyflakes
    "I",   # isort (organização de imports)
    "B",   # flake8-bugbear
    "UP",  # pyupgrade
    "SIM", # flake8-simplify
]
ignore = []
fixable = ["ALL"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
skip-magic-trailing-comma = false
line-ending = "auto"

# -------------------------------------------------------------
# Testes e Cobertura: Pytest & Pytest-Cov
# -------------------------------------------------------------
[tool.pytest.ini_options]
minversion = "7.0"
testpaths = ["tests"]
pythonpath = ["src"]
addopts = """
    -v
    --cov=src/projeto
    --cov-report=term-missing
    --cov-report=html
    --cov-fail-under=50
"""
```

---

### 3.6. Configuração da Documentação (`mkdocs-material`)
Crie o arquivo `mkdocs.yml` na raiz:

```yaml
site_name: Documentação do Projeto
site_description: Especificações técnicas e guias do projeto.
theme:
  name: material
  language: pt-BR
  palette:
    - scheme: default
      primary: indigo
      accent: indigo
      toggle:
        icon: material/weather-night
        name: Mudar para modo escuro
    - scheme: slate
      primary: indigo
      accent: indigo
      toggle:
        icon: material/weather-sunny
        name: Mudar para modo claro
  features:
    - content.code.copy
    - navigation.expand
    - search.suggest

plugins:
  - search

nav:
  - Início: index.md
```

Crie o arquivo `docs/index.md`:
```markdown
# Bem-vindo à Documentação

Este projeto segue as convenções e padrões estabelecidos na `skill.md`.

## Estrutura do Projeto
- **Linguagem:** Python
- **Gerenciador de Dependências:** Poetry
- **Qualidade de Código:** Ruff
- **Testes:** Pytest com cobertura mínima de 50%
```

---

## 4. Comandos Padrão do Dia a Dia

> **Regra de Ouro do Isolamento:** Todas as ferramentas e comandos de desenvolvimento DEVEM ser executados obrigatoriamente através do `poetry run` ou com a venv do Poetry ativada. **Nunca** execute ferramentas diretamente no Python global da máquina.

| Ação | Comando |
| :--- | :--- |
| **Ativar Ambiente Virtual** | `poetry shell` |
| **Instalar Dependência de Produção** | `poetry add <pacote>` |
| **Instalar Dependência de Dev** | `poetry add --group dev <pacote>` |
| **Verificar Linter (Ruff)** | `poetry run ruff check .` |
| **Corrigir Linter Automaticamente** | `poetry run ruff check . --fix` |
| **Verificar Formatação** | `poetry run ruff format . --check` |
| **Aplicar Formatação de Código** | `poetry run ruff format .` |
| **Executar Testes com Cobertura (≥ 50%)** | `poetry run pytest` |
| **Servidor Local de Documentação** | `poetry run mkdocs serve` |
| **Build da Documentação Estática** | `poetry run mkdocs build` |

---

## 5. Critérios de Validação (Checklist)

O agente de IA ou desenvolvedor **só deve considerar a tarefa concluída** após validar integralmente os itens abaixo:

- [ ] **Python Version Fixado:** Arquivo `.python-version` existe na raiz gerado pelo `pyenv local`.
- [ ] **Ambiente Virtual Isolado:** Diretório `.venv` presente na raiz do projeto (`poetry config virtualenvs.in-project true`).
- [ ] **Estrutura de Pastas:** Diretórios `src/projeto/`, `tests/` e `docs/` devidamente estruturados com `__init__.py`.
- [ ] **Linting Limpo:** `poetry run ruff check .` executa e passa sem erros.
- [ ] **Formatação Válida:** `poetry run ruff format . --check` confirma que todo o código está em conformidade com o Ruff.
- [ ] **Cobertura Mínima de 50%:** `poetry run pytest` executa todos os testes e a cobertura sobre `src/projeto` é de **no mínimo 50%**, sem falhas no `--cov-fail-under=50`.
- [ ] **Documentação Operacional:** `mkdocs.yml` configurado com tema `material` e comando `poetry run mkdocs build` gera a pasta `site/` sem erros.
