# Arquitetura do Sistema

O **F1 Dashboard** segue uma arquitetura limpa em camadas com o layout canônico `src/`, desacoplando ingestão HTTP, validação de domínio, regras de negócio analíticas e renderização Streamlit.

---

## Diagrama de Arquitetura

```mermaid
flowchart LR
    API["API OpenF1 v1<br/>(HTTP / JSON)"] --> ING["ingestion/<br/>OpenF1Client"]
    ING --> DOM["domain/<br/>Pydantic v2"]
    DOM --> PROC["processing/<br/>Regras de Negócio"]
    UTILS["utils/<br/>Config, Logger &<br/>Nacionalidades"] --> PROC
    UTILS --> UI["ui/<br/>Páginas, Builders &<br/>Data Loaders"]
    PROC --> UI
    UI --> APP["dashboard.py<br/>Streamlit Multipage"]
    FLAG["FlagCDN<br/>(PNG Flags)"] --> UI
```

---

## Fluxo de Carregamento e Cache

Para evitar estouro do rate limit da API OpenF1 e garantir resposta rápida ao alternar entre páginas, o carregamento é dividido em pacotes cacheados via `@st.cache_data(ttl=3600)`:

```mermaid
sequenceDiagram
    actor User as Usuário
    participant App as Streamlit UI
    participant Cache as data_loader (TTL 1h)
    participant API as OpenF1 API

    User->>App: Seleciona Temporada (ex.: 2026)
    App->>Cache: load_season_bundle(year)
    Cache->>API: GET /meetings?year=2026
    Cache->>API: GET /sessions?year=2026
    Cache->>API: GET /session_result?meeting_key>=min&meeting_key<=max
    Cache->>API: GET /drivers?meeting_key>=min&meeting_key<=max
    Cache-->>App: SeasonBundle (meetings, sessions, results, drivers)

    alt Página 1 — Última Corrida
        App->>Cache: load_race_details(race_sk, meeting_key, quali_sk)
        Cache->>API: /session_result, /starting_grid, /laps, /pit, /championship_drivers
        Cache-->>App: RaceDetailsBundle
    else Página 2 — Resumo da Temporada
        App->>Cache: load_championship_standings_data(latest_race_sk)
        Cache->>API: GET /championship_drivers?session_key=latest_race_sk
        Cache-->>App: Standings + GP Winners (sem requisições extras)
    else Página 3 — Voltas Mais Rápidas
        App->>Cache: load_race_fastest_lap(session_key) por GP (cache individual)
        Cache->>API: GET /laps?session_key=...&is_pit_out_lap=false
        Cache-->>App: Melhor volta válida por GP (Qualifying/Practice já em SeasonBundle)
    end
```

---

## Estrutura de Diretórios

```text
projeto_F1/
├── .github/
│   ├── actions/setup-poetry-env/action.yml   # Action composta de setup Python/Poetry + cache
│   └── workflows/ci.yml                      # Pipeline de CI (quality, test, docs)
├── docs/                                     # Documentação técnica MkDocs Material
├── src/projeto_f1/
│   ├── dashboard.py                          # Entry point multipágina (st.navigation)
│   ├── domain/
│   │   ├── meeting.py                        # Modelo Meeting (com is_cancelled e country_flag)
│   │   ├── session.py                        # Modelo Session (com is_cancelled)
│   │   ├── driver.py                         # Modelo Driver (normalização de cor #RRGGBB)
│   │   ├── lap.py                            # Modelos Lap e EnrichedLap
│   │   ├── results.py                        # SessionResult, StartingGridEntry, PitStop, ChampionshipDriver
│   │   └── analytics.py                      # Modelos agregados das 3 páginas (DriverIdentity, RaceSummary, etc.)
│   ├── ingestion/
│   │   ├── client.py                         # OpenF1Client com throttling, retry 429 e range filters
│   │   └── exceptions.py                     # OpenF1BaseError, OpenF1APIError, OpenF1ConnectionError
│   ├── processing/
│   │   ├── filters.py                        # Saneamento de voltas válidas (sem out-lap / nulos)
│   │   ├── formatters.py                     # Cronômetro, duração de corrida, deltas, pit stops e datas
│   │   ├── ranking.py                        # Cálculo de ranking Top N voltas
│   │   ├── race_summary.py                   # Lógica da Página 1 (pódio, destaques, classificação e Top 5)
│   │   ├── season_summary.py                 # Lógica da Página 2 (KPIs, campeonato e vencedores)
│   │   └── fastest_laps.py                   # Lógica da Página 3 (GP, Classificação, Treino Livre e líder)
│   ├── ui/
│   │   ├── styles.py                         # CSS customizado, KPI cards e ImageColumn de bandeiras
│   │   ├── data_loader.py                    # Funções cacheadas de integração com OpenF1Client
│   │   ├── builders.py                       # Construtores puros de DataFrames e spec Vega-Lite
│   │   ├── page_last_race.py                 # Renderização da Página 1
│   │   ├── page_season.py                    # Renderização da Página 2
│   │   └── page_fastest_laps.py              # Renderização da Página 3
│   └── utils/
│       ├── config.py                         # Configurações globais e temporadas disponíveis
│       ├── logger.py                         # Logger estruturado
│       └── nationalities.py                  # Códigos FIA/ISO, URLs FlagCDN e fallback de pilotos 2023–2026
└── tests/
    ├── conftest.py                           # Fixtures compartilhadas
    └── unit/                                 # Testes unitários isolados (cobertura > 72%)
```

---

## Decisões Arquiteturais

!!! note "Separação estrita entre lógica e apresentação"
    Toda regra de negócio (`processing/`) e construção de tabelas/especificações gráficas (`ui/builders.py`) é implementada em **funções puras**, sem dependência direta de execução do servidor Streamlit. Isso permite testar mais de 95% do domínio e processamento de forma determinística e instantânea no Pytest.

!!! note "Consultas em lote e resiliência"
    Em vez de fazer dezenas de chamadas sequenciais para montar a temporada, `load_season_bundle` utiliza operadores relacionais nativos da OpenF1 (`meeting_key>=...&meeting_key<=...`) para baixar todos os resultados e pilotos da temporada em apenas **2 chamadas HTTP**. O `OpenF1Client` ainda aplica espaçamento mínimo e retentativa automática em caso de HTTP `429`.

!!! note "Resolução de nacionalidade e bandeiras multiplataforma"
    Como a API OpenF1 retorna `country_code = null` nas temporadas 2025 e 2026, e o Windows não renderiza emojis de bandeiras regionais em navegadores, `utils/nationalities.py` combina um registro curado de pilotos (2023–2026) com URLs PNG via `flagcdn.com` (`Access-Control-Allow-Origin: *`), garantindo bandeiras reais em HTML, tabelas e gráficos Vega-Lite.
