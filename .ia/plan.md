# Plano de Implementação: F1 Dashboard

Este documento estabelece o plano detalhado, estruturado em fases acionáveis, para o desenvolvimento e implantação do **F1 Dashboard**. O plano combina as regras de negócio e especificações de endpoints documentadas em [`doc_api.md`](file:///c:/PROJETOS%20PYTHON/projeto_F1/doc_api.md) com os rigorosos padrões de engenharia de software estipulados na [`skill.md`](file:///c:/PROJETOS%20PYTHON/projeto_F1/skill.md).

---

## 1. Visão Geral e Arquitetura do Projeto

### 1.1. Objetivo
Desenvolver uma aplicação analítica interativa com **Streamlit** que consome a API aberta **OpenF1**, permitindo consultar eventos, sessões e pilotos da Fórmula 1 para filtrar, calcular e exibir o **Top 5 voltas mais rápidas por circuito**, com detalhamento por setor, telemetria de velocidades e identificação visual das escuderias.

### 1.2. Padrões Técnicos Obrigatórios
- **Python:** Versão fixada via `pyenv` gerando `.python-version`.
- **Gerenciador de Dependências:** `Poetry` com ambiente virtual isolado no projeto (`.venv`).
- **Qualidade de Código:** `Ruff` como linter e formatador único, configurado no `pyproject.toml`.
- **Testes e Cobertura:** `pytest` e `pytest-cov`, exigindo cobertura mínima de **50%** em `src/projeto_f1` (`--cov-fail-under=50`).
- **Validação de Dados:** `Pydantic v2` para modelagem estrita dos payloads da API OpenF1.
- **Documentação:** `MkDocs Material` com build e navegação estruturada.

### 1.3. Arquitetura em Camadas
O código fonte adotará o layout `src/` modular, desacoplando ingestão de dados, modelos de domínio, processamento analítico e camada de apresentação:

```text
projeto_F1/
├── .python-version               # Versão do Python fixada pelo pyenv
├── pyproject.toml                # Configuração do Poetry, Ruff e Pytest
├── mkdocs.yml                    # Configuração da documentação MkDocs Material
├── README.md                     # Apresentação do projeto e instruções
├── doc_api.md                    # Documentação técnica da API OpenF1
├── skill.md                      # Padrões e diretrizes técnicas do projeto
├── plan.md                       # Este plano de implementação
├── docs/                         # Documentação técnica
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
│       └── utils/                # Configurações globais, cache e logger
│           ├── __init__.py
│           ├── config.py
│           └── logger.py
└── tests/
    ├── __init__.py
    ├── conftest.py               # Fixtures de mocks da API OpenF1
    └── unit/
        ├── __init__.py
        ├── test_domain_models.py
        ├── test_openf1_client.py
        ├── test_lap_processing.py
        └── test_formatters.py
```

---

## 2. Fases de Execução

```mermaid
flowchart TD
    F1["Fase 1: Ambiente e Configurações Base"] --> F2["Fase 2: Modelagem de Domínio (Pydantic v2)"]
    F2 --> F3["Fase 3: Cliente de Ingestão OpenF1"]
    F3 --> F4["Fase 4: Processamento e Ranking Top 5"]
    F4 --> F5["Fase 5: Dashboard Streamlit"]
    F5 --> F6["Fase 6: Suíte de Testes e Cobertura (≥ 50%)"]
    F6 --> F7["Fase 7: Documentação com MkDocs Material"]
    F7 --> F8["Fase 8: Auditoria Final e Checklist"]
```

---

### Fase 1: Ambiente, Dependências e Configurações Base
**Objetivo:** Estabelecer o ambiente virtual, fixar a versão de runtime e configurar o `pyproject.toml` em conformidade estrita com a `skill.md`.

- [ ] **1.1. Fixação da versão do Python:**
  - Executar `pyenv local 3.12.2` (ou versão 3.12+ instalada) para gerar `.python-version`.
- [ ] **1.2. Configuração do Poetry:**
  - Garantir `.venv` local: `poetry config virtualenvs.in-project true --local`.
  - Atualizar `pyproject.toml` com dependências de produção:
    - `streamlit`
    - `pydantic` ($\ge 2.0$)
    - `httpx` (ou `requests`)
    - `pandas`
  - Adicionar dependências no grupo de desenvolvimento (`--group dev`):
    - `ruff`
    - `pytest`
    - `pytest-cov`
    - `pytest-mock`
    - `mkdocs-material`
- [ ] **1.3. Configuração de Ferramentas no `pyproject.toml`:**
  - `[tool.ruff]`: Regras de linting (`E`, `W`, `F`, `I`, `B`, `UP`, `SIM`), line-length = 88, formatador double quotes.
  - `[tool.pytest.ini_options]`: `testpaths = ["tests"]`, `pythonpath = ["src"]`, `addopts = "-v --cov=src/projeto_f1 --cov-report=term-missing --cov-report=html --cov-fail-under=50"`.
- [ ] **1.4. Scaffolding de Diretórios:**
  - Criar estrutura completa de pastas e arquivos `__init__.py`.

---

### Fase 2: Modelagem de Domínio e Validação de Dados (Pydantic v2)
**Objetivo:** Criar modelos tipados para cada entidade retornada pela API OpenF1 conforme mapeado no `doc_api.md`.

- [ ] **2.1. Modelo `Meeting` (`src/projeto_f1/domain/meeting.py`):**
  - Mapear: `meeting_key`, `meeting_name`, `meeting_official_name`, `circuit_key`, `circuit_short_name`, `circuit_type`, `country_name`, `country_code`, `date_start`, `date_end`, `gmt_offset`.
- [ ] **2.2. Modelo `Session` (`src/projeto_f1/domain/session.py`):**
  - Mapear: `session_key`, `meeting_key`, `session_name`, `session_type` (`Practice`, `Qualifying`, `Race`, `Sprint`), `date_start`, `date_end`, `circuit_short_name`.
- [ ] **2.3. Modelo `Driver` (`src/projeto_f1/domain/driver.py`):**
  - Mapear: `driver_number`, `broadcast_name`, `full_name`, `name_acronym`, `team_name`, `team_colour` (com validador para prefixar `#` caso necessário), `headshot_url`, `country_code`.
- [ ] **2.4. Modelo `Lap` (`src/projeto_f1/domain/lap.py`):**
  - Mapear: `meeting_key`, `session_key`, `driver_number`, `lap_number`, `lap_duration` (float opcional/nullable), `duration_sector_1`, `duration_sector_2`, `duration_sector_3`, `is_pit_out_lap`, `i1_speed`, `i2_speed`, `st_speed`, `date_start`.
- [ ] **2.5. Modelo Composto `EnrichedLap` / `TopLapResult`:**
  - Representa a volta processada associada aos dados completos do piloto, posições relativas e setorização.

---

### Fase 3: Camada de Ingestão e Integração HTTP (`OpenF1Client`)
**Objetivo:** Desenvolver o cliente de integração com a API OpenF1 resiliente e com tratamento de erros.

- [ ] **3.1. Implementação do Cliente Base (`src/projeto_f1/ingestion/client.py`):**
  - URL Base: `https://api.openf1.org/v1`.
  - Tratamento de parâmetros de busca relacionais (`=`, `>=`, `<=`, etc.).
  - Configuração de timeouts e headers apropriados.
- [ ] **3.2. Métodos de Consulta:**
  - `get_meetings(year: int, country_name: str | None = None) -> list[Meeting]`
  - `get_sessions(meeting_key: int | str, session_type: str | None = None) -> list[Session]`
  - `get_drivers(session_key: int | str) -> list[Driver]`
  - `get_laps(session_key: int | str, driver_number: int | None = None) -> list[Lap]`
- [ ] **3.3. Tratamento de Exceções e Resiliência:**
  - Criar `OpenF1APIError`, `OpenF1ConnectionError` e `ResourceNotFoundError` em `exceptions.py`.
  - Implementar estratégia de cache em memória (`@st.cache_data` ou cache simples com TTL) para dados de sessões passadas.

---

### Fase 4: Processamento de Dados, Regras de Negócio e Ranking
**Objetivo:** Implementar o motor de regras de negócio para saneamento de voltas e cálculo do ranking Top 5.

- [ ] **4.1. Regras de Filtragem (`src/projeto_f1/processing/filters.py`):**
  - Descartar voltas de saída de box: `is_pit_out_lap == True`.
  - Descartar voltas sem tempo registrado ou canceladas: `lap_duration is None` ou `lap_duration <= 0`.
- [ ] **4.2. Algoritmo de Ranking (`src/projeto_f1/processing/ranking.py`):**
  - Ordenar voltas válidas de forma ascendente por `lap_duration`.
  - Desduplicar voltas caso seja requerido apenas a melhor volta de cada piloto ou retornar as 5 voltas mais rápidas absolutas da sessão.
  - Selecionar as 5 primeiras posições (Top 5).
  - Enriquecer as voltas com os dados do respectivo piloto (`Driver`).
- [ ] **4.3. Formatadores e Utilitários de Tempo (`src/projeto_f1/processing/formatters.py`):**
  - Conversor de segundos para formato cronômetro oficial: `M:SS.mmm` (ex.: `72.584` $\to$ `1:12.584`).
  - Cálculo de gap/delta de tempo em relação ao líder da volta mais rápida (`+0.125s`).
  - Formatação e tratamento da cor da equipe (garantir padrão hexadecimal CSS).

---

### Fase 5: Interface Interativa com Streamlit
**Objetivo:** Construir um dashboard web fluido, intuitivo e com visualização analítica profissional.

- [ ] **5.1. Barra Lateral de Filtros Hierárquicos:**
  - Seleção de Temporada/Ano (ex.: `2023`, `2024`).
  - Seleção de Grande Prêmio / Circuito (`Meeting`), listando países e nomes amigáveis.
  - Seleção de Sessão (`Qualifying`, `Race`, `Sprint`, `Practice`).
- [ ] **5.2. Área de Destaque da Sessão:**
  - Exibição de metadados do circuito: nome curto, país, datas e tipo de traçado.
- [ ] **5.3. Painel do Top 5 Voltas Mais Rápidas:**
  - Cards ou tabela personalizada com:
    - Posição no ranking (1º ao 5º).
    - Foto do piloto (`headshot_url`) e badge da sigla (`VER`, `HAM`, etc.).
    - Nome completo e escuderia (com indicador de cor oficial da equipe `team_colour`).
    - Tempo total da volta no padrão `1:MM.mmm` e gap para o P1.
    - Tempos dos três setores (`S1`, `S2`, `S3`).
    - Velocidade aferida no Speed Trap (`st_speed` em km/h).
- [ ] **5.4. Gráficos Comparativos:**
  - Gráfico de barras comparando a duração dos setores entre os 5 primeiros colocados.
- [ ] **5.5. Tratamento de Estados de Espera e Feedback:**
  - Indicadores de carregamento (`st.spinner`) durante requisições.
  - Mensagens amigáveis caso uma sessão não possua voltas válidas (ex.: cancelamento por chuva).

---

### Fase 6: Suíte de Testes Unitários e Cobertura ($\ge 50\%$)
**Objetivo:** Garantir a estabilidade e a qualidade de software através de testes automatizados completos e isolados.

- [ ] **6.1. Fixtures e Mocks (`tests/conftest.py`):**
  - Payloads de exemplo baseados no retorno real documentado no `doc_api.md` (meetings, sessions, drivers, laps).
- [ ] **6.2. Testes de Modelos Pydantic (`tests/unit/test_domain_models.py`):**
  - Validação de tipagem, tratamento de campos nulos em `lap_duration` e normalização do código hexadecimal de cor.
- [ ] **6.3. Testes do Cliente HTTP (`tests/unit/test_openf1_client.py`):**
  - Mocks de chamadas com respostas de sucesso (200), erro de conexão e erro de API (404/500).
- [ ] **6.4. Testes de Regras de Negócio e Ranking (`tests/unit/test_lap_processing.py`):**
  - Validação do descarte de `is_pit_out_lap == True`.
  - Validação do descarte de voltas com `lap_duration == None`.
  - Validação da ordenação estrita e corte no Top 5.
- [ ] **6.5. Testes de Formatadores (`tests/unit/test_formatters.py`):**
  - Testes do conversor de tempo para string `M:SS.mmm`.
- [ ] **6.6. Validação da Cobertura de Código:**
  - Executar `poetry run pytest` e confirmar cobertura $\ge 50\%$ em `src/projeto_f1`.

---

### Fase 7: Documentação com MkDocs Material
**Objetivo:** Gerar documentação técnica navegável, elegante e acessível via navegador.

- [ ] **7.1. Configuração do `mkdocs.yml`:**
  - Configuração do tema `material`, paleta clara/escura e suporte à busca.
- [ ] **7.2. Criação das Páginas Técnicas em `docs/`:**
  - `docs/index.md`: Apresentação geral do projeto e tecnologias.
  - `docs/arquitetura.md`: Descrição das camadas (`domain`, `ingestion`, `processing`, `presentation`).
  - `docs/api_openf1.md`: Guia resumido dos endpoints da OpenF1 utilizados e sintaxe de filtros.
  - `docs/desenvolvimento.md`: Comandos para setup local, execução do linter, testes e execução do Streamlit.
- [ ] **7.3. Teste e Validação da Documentação:**
  - Testar servidor local com `poetry run mkdocs serve`.
  - Testar build estática com `poetry run mkdocs build`.

---

### Fase 8: Auditoria de Qualidade e Checklist de Entrega
**Objetivo:** Validação final cruzada contra todos os critérios estipulados na `skill.md`.

- [ ] **8.1. Verificação do Isolamento:**
  - Confirmar que nenhuma biblioteca está instalada globalmente e que todos os scripts executam via `poetry run`.
- [ ] **8.2. Auditoria do Ruff:**
  - Executar `poetry run ruff check .` $\to$ Nenhuma violação reportada.
  - Executar `poetry run ruff format . --check` $\to$ Código 100% formatado.
- [ ] **8.3. Auditoria de Testes:**
  - Executar `poetry run pytest` $\to$ 100% dos testes passando com cobertura $\ge 50\%$.
- [ ] **8.4. Build da Documentação:**
  - Executar `poetry run mkdocs build` $\to$ Pasta `site/` gerada sem avisos de links quebrados.

---

## 3. Matriz de Rastreabilidade

| Requisito | Origem | Módulo / Arquivo Responsável | Status no Plano |
| :--- | :--- | :--- | :--- |
| **Fixação de Versão Python** | `skill.md` (Item 1) | `.python-version` | Fase 1 |
| **Gerenciamento de Dependências** | `skill.md` (Item 1) | `pyproject.toml` | Fase 1 |
| **Isolamento de Ambiente Virtual** | `skill.md` (Item 1) | `.venv` / `poetry config` | Fase 1 & 8 |
| **Linting e Formatação** | `skill.md` (Item 2) | `[tool.ruff]` no `pyproject.toml` | Fase 1 & 8 |
| **Testes e Cobertura $\ge 50\%$** | `skill.md` (Item 3) | `tests/unit/` e `[tool.pytest.ini_options]` | Fase 1 & 6 |
| **Documentação MkDocs Material** | `skill.md` (Item 4) | `mkdocs.yml` e `docs/` | Fase 7 |
| **Endpoints OpenF1 (`meetings`, `sessions`, `drivers`, `laps`)** | `doc_api.md` (Itens 2 e 3) | `src/projeto_f1/ingestion/client.py` | Fase 3 |
| **Filtro de Voltas Válidas (sem out-lap, sem nulos)** | `doc_api.md` (Item 6) | `src/projeto_f1/processing/filters.py` | Fase 4 |
| **Ranking Top 5 Voltas Mais Rápidas** | `README.md` | `src/projeto_f1/processing/ranking.py` | Fase 4 |
| **Interface Interativa Web** | `README.md` | `src/projeto_f1/dashboard.py` | Fase 5 |

---

## 4. Guia Rápido de Comandos do Projeto

```bash
# Ativar venv ou executar comandos
poetry run python -m src.projeto_f1.dashboard

# Rodar o dashboard Streamlit
poetry run streamlit run src/projeto_f1/dashboard.py

# Verificar e aplicar correções de código (Ruff)
poetry run ruff check . --fix
poetry run ruff format .

# Executar testes unitários com medição de cobertura
poetry run pytest

# Executar servidor da documentação localmente
poetry run mkdocs serve

# Gerar build estática dos documentos
poetry run mkdocs build
```
