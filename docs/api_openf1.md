# Integração com a API OpenF1

A **API OpenF1** (`https://api.openf1.org/v1`) fornece dados abertos de cronometragem, resultados oficiais, paradas nos boxes, grid de largada e classificação do campeonato da Fórmula 1 a partir da temporada de **2023**.

---

## Endpoints Consumidos

| # | Endpoint | Uso no Dashboard | Consultas Aplicadas |
| :-: | :--- | :--- | :--- |
| 1 | `/v1/meetings` | Calendário de GPs, país sede e flag de cancelamento | `?year=2026` |
| 2 | `/v1/sessions` | Sessões da temporada (GP, Sprint, Classificação e Treinos) | `?year=2026` |
| 3 | `/v1/drivers` | Metadados dos pilotos, fotos e cores das equipes | `?meeting_key>=...&meeting_key<=...` |
| 4 | `/v1/session_result` | Classificação de corridas, vencedores e melhores tempos de Quali/FP | `?session_key=...` e `?meeting_key>=...&meeting_key<=...` |
| 5 | `/v1/starting_grid` | Grid de largada oficial para cálculo de posições ganhas | `?session_key=<qualifying_key>` |
| 6 | `/v1/pit` | Tempo de parada nos boxes para o destaque de pitstop mais rápido | `?session_key=<race_key>` |
| 7 | `/v1/championship_drivers` | Top 5 na Página 1 e gráfico completo de pontuação na Página 2 | `?session_key=<race_key>` |
| 8 | `/v1/laps` | Volta mais rápida e maior velocidade na corrida (Páginas 1 e 3) | `?session_key=<race_key>&is_pit_out_lap=false` |

---

## Exemplos de Payloads Reais

=== "`/v1/session_result` (Corrida)"

    ```json
    {
      "position": 1,
      "driver_number": 12,
      "number_of_laps": 57,
      "points": 25.0,
      "dnf": false,
      "dns": false,
      "dsq": false,
      "duration": 5038.209,
      "gap_to_leader": 0,
      "meeting_key": 1301,
      "session_key": 11428
    }
    ```

=== "`/v1/session_result` (Classificação)"

    ```json
    {
      "position": 1,
      "driver_number": 1,
      "number_of_laps": 24,
      "dnf": false,
      "dns": false,
      "dsq": false,
      "duration": [90.939, 89.207, 87.47],
      "gap_to_leader": [0.0, 2.462, 0.0],
      "meeting_key": 1299,
      "session_key": 11408
    }
    ```

=== "`/v1/pit`"

    ```json
    {
      "date": "2026-11-29T16:16:38.053000+00:00",
      "session_key": 11428,
      "meeting_key": 1301,
      "driver_number": 18,
      "lap_number": 8,
      "stop_duration": 2.1,
      "lane_duration": 24.8,
      "pit_duration": 24.8
    }
    ```

=== "`/v1/championship_drivers`"

    ```json
    {
      "meeting_key": 1301,
      "session_key": 11428,
      "driver_number": 12,
      "position_start": 1,
      "position_current": 1,
      "points_start": 402.0,
      "points_current": 427.0
    }
    ```

---

## Particularidades da API e Soluções Implementadas

!!! warning "`/v1/starting_grid` é vinculado à sessão de Classificação (`Qualifying`)"
    Consultar `starting_grid?session_key=<race_key>` retorna HTTP `404`. Em fins de semana com Sprint, consultar apenas por `meeting_key` retorna 44 linhas (grid da Sprint + grid do GP). Por isso, `find_qualifying_session()` localiza especificamente a sessão `session_name == "Qualifying"` do evento antes de consultar `/v1/starting_grid`.

!!! warning "Posições não numéricas em `/v1/session_result`"
    Em abandonos ou casos especiais, o campo `position` pode retornar strings como `"RT"` (*Retired*) em vez de `null`. O validador `SessionResult.normalize_position` converte com segurança qualquer valor não numérico para `None`.

!!! warning "`country_code = null` nas temporadas 2025 e 2026"
    A API passou a omitir `country_code` em `/v1/drivers` a partir de 2025. O módulo `utils/nationalities.py` aplica fallback hierárquico (`country_code` → nome completo normalizado → sigla de 3 letras) para resolver 100% dos pilotos de 2023 a 2026 com bandeira PNG e nome do país em português.

!!! info "`stop_duration` vs `pit_duration` (2023 vs 2024–2026)"
    Na temporada de 2023, `stop_duration` (tempo estacionário na troca de pneus) retorna `null`. O cálculo de pitstop mais rápido prioriza `stop_duration > 0` e realiza fallback automático para `pit_duration` / `lane_duration`, sinalizando claramente no card se a métrica é **Parada nos boxes** ou **Pit lane**.

!!! tip "Rate Limit (`429`) e Cache"
    O `OpenF1Client` aplica espaçamento mínimo configurável entre requisições (`API_MIN_REQUEST_INTERVAL = 0.35s`) e realiza retentativa automática com backoff ao receber `429 Too Many Requests`. Na camada de interface, todas as respostas são armazenadas com `@st.cache_data(ttl=3600)`.
