# Arquitetura do Sistema

O **F1 Dashboard** foi concebido sob princípios de arquitetura limpa e modular com o layout canônico `src/`, garantindo separação de responsabilidades entre ingestão, modelo de domínio, regras de negócio e camada de visualização.

---

## 🏗️ Estrutura em Camadas

```text
src/projeto_f1/
├── domain/        # Camada de Entidades e Validação (Pydantic v2)
├── ingestion/     # Camada de Integração HTTP e Consumo da API OpenF1
├── processing/    # Camada de Negócio (Saneamento, Ranking e Formatação)
├── utils/         # Configurações globais, constantes e logging
└── dashboard.py   # Camada de Apresentação (Streamlit UI)
```

---

## 🧩 Detalhamento dos Módulos

### 1. Camada de Domínio (`domain/`)
Modela os contratos de dados provenientes da OpenF1 utilizando **Pydantic v2**:
- `Meeting`: Grandes Prêmios e testes, incluindo identificadores de circuito, datas e país.
- `Session`: Sessões de pista (Treinos Livres, Classificação, Sprint e Corrida).
- `Driver`: Pilotos inscritos, números oficiais, siglas e cores normalizadas em hexadecimal CSS (`#RRGGBB`).
- `Lap`: Voltas registradas, tempos totais, durações parciais por setor e velocidades nos intermediários.
- `EnrichedLap`: Modelo composto que agrega uma volta válida aos dados do piloto, posições relativas e formatação de cronômetro.

### 2. Camada de Ingestão (`ingestion/`)
- `OpenF1Client`: Cliente síncrono baseado em `httpx` com tratamento de timeouts, falhas de conectividade e validação automática de respostas HTTP.
- `exceptions.py`: Hierarquia tipada com `OpenF1BaseError`, `OpenF1APIError` e `OpenF1ConnectionError`.

### 3. Camada de Processamento (`processing/`)
- `filters.py`: Isola as regras esportivas de saneamento — exclusão de voltas de saída dos boxes (`is_pit_out_lap == True`) e voltas deletadas ou incompletas (`lap_duration is None` ou `<= 0`).
- `ranking.py`: Ordenação estrita das voltas válidas em ordem crescente de tempo e geração do Top 5, com suporte à desduplicação por piloto.
- `formatters.py`: Conversão de tempos em segundos para o formato oficial de cronômetro (`M:SS.mmm`), cálculo de deltas em relação ao líder (`+0.125s` ou `LÍDER`) e formatação de velocidades em km/h.

### 4. Camada de Apresentação (`dashboard.py`)
- Aplicação interativa em **Streamlit** com barra lateral hierárquica (Ano $\to$ Grande Prêmio $\to$ Sessão).
- Cache estratégico de consultas utilizando `@st.cache_data(ttl=3600)`.
- Cards de telemetria estilizados com as cores oficiais das escuderias e gráfico comparativo de setores.
