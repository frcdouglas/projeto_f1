# Documentação da API OpenF1

Guia de referência técnica da **API OpenF1** (`https://openf1.org/docs/#api-endpoints`), cobrindo os conceitos fundamentais, sintaxe de consultas, parâmetros e especificações de cada endpoint.

---

## 1. Visão Geral e Características da API

* **URL Base:** `https://api.openf1.org/v1`
* **Autenticação:** Aberta e pública (não exige chaves de API nem tokens).
* **Formato de Dados:** JSON por padrão. Suporta download formatado em CSV adicionando o parâmetro `csv=true` na query string.
* **Cobertura Temporal:** Dados estruturados e detalhados a partir da temporada de 2023.

### 1.1 Sintaxe de Consultas e Operadores
A API OpenF1 aceita parâmetros de query com operadores relacionais diretamente na URL:

| Operador | Exemplo | Descrição |
| :--- | :--- | :--- |
| `=` | `?year=2024` | Igualdade exata |
| `>=` | `?lap_duration>=80.0` | Maior ou igual |
| `<=` | `?lap_number<=15` | Menor ou igual |
| `>` | `?i1_speed>300` | Maior que |
| `<` | `?date_start<2024-06-01` | Menor que (datas ou números) |
| Chave `latest` | `?session_key=latest` | Retorna o registro mais recente disponível |

> [!IMPORTANT]
> **A API OpenF1 não possui um endpoint dedicado `/circuits`.**
> As entidades de circuitos e pistas estão embutidas diretamente nos endpoints `/meetings` e `/sessions` por meio dos atributos `circuit_key` e `circuit_short_name`.

---

## 2. Endpoints de Calendário e Estrutura de Eventos

### 2.1 Meetings (`/v1/meetings`)
Representa um fim de semana completo de evento (Grande Prêmio ou testes oficiais de pré-temporada).

* **Rota:** `GET https://api.openf1.org/v1/meetings`
* **Parâmetros de Filtro Comuns:**
  * `year` (int): Ano da temporada (ex.: `2023`, `2024`).
  * `meeting_key` (int ou `latest`): Identificador único do evento.
  * `country_name` (str): País sede (ex.: `Brazil`, `Monaco`, `Italy`).
  * `circuit_short_name` (str): Nome curto do circuito (ex.: `Interlagos`, `Silverstone`).
  * `circuit_key` (int): Identificador numérico do circuito.
* **Campos Retornados:**
  * `meeting_key` (int): Identificador único do evento.
  * `meeting_name` (str): Nome comum do evento (ex.: `"São Paulo Grand Prix"`).
  * `meeting_official_name` (str): Nome comercial oficial completo.
  * `circuit_key` (int): Código numérico do circuito.
  * `circuit_short_name` (str): Nome curto do circuito.
  * `circuit_type` (str): Tipo da pista (`"Permanent"`, `"Temporary - Street"`, etc.).
  * `country_key` (int), `country_code` (str), `country_name` (str): Dados geográficos do país.
  * `date_start` (datetime), `date_end` (datetime): Início e término do evento (ISO 8601).
  * `gmt_offset` (str): Fuso horário local em relação ao GMT.
* **Exemplo de Requisição:**
  ```http
  GET https://api.openf1.org/v1/meetings?year=2024&country_name=Brazil
  ```

---

### 2.2 Sessions (`/v1/sessions`)
Representa uma sessão oficial individual de pista (Treinos Livres, Classificação, Corrida Sprint ou Grande Prêmio).

* **Rota:** `GET https://api.openf1.org/v1/sessions`
* **Parâmetros de Filtro Comuns:**
  * `meeting_key` (int ou `latest`): Código do evento associado.
  * `session_key` (int ou `latest`): Código único da sessão.
  * `session_type` (str): Tipo da sessão (`Practice`, `Qualifying`, `Race`, `Sprint`).
  * `session_name` (str): Nome da sessão (ex.: `"Practice 1"`, `"Qualifying"`, `"Race"`).
  * `year` (int): Ano da temporada.
* **Campos Retornados:**
  * `session_key` (int): Identificador único da sessão (chave primária para buscas de voltas, pilotos e telemetria).
  * `meeting_key` (int): Chave do evento ao qual a sessão pertence.
  * `session_name` (str): Nome da sessão.
  * `session_type` (str): Categoria da sessão.
  * `date_start` (datetime), `date_end` (datetime): Horários de abertura e fechamento de pista.
  * `gmt_offset` (str): Fuso horário local.
  * `circuit_key` (int), `circuit_short_name` (str), `country_name` (str): Metadados da pista.
* **Exemplo de Requisição:**
  ```http
  GET https://api.openf1.org/v1/sessions?meeting_key=1229&session_type=Race
  ```

---

## 3. Endpoints de Pilotos e Voltas

### 3.1 Drivers (`/v1/drivers`)
Metadados cadastrais e esportivos dos pilotos participantes de uma determinada sessão.

* **Rota:** `GET https://api.openf1.org/v1/drivers`
* **Parâmetros de Filtro Comuns:**
  * `session_key` (int ou `latest`): Sessão na qual o piloto participou.
  * `driver_number` (int): Número permanente do carro do piloto (ex.: `1`, `44`, `16`).
  * `team_name` (str): Nome da equipe (ex.: `"Ferrari"`, `"Red Bull Racing"`).
* **Campos Retornados:**
  * `driver_number` (int): Número de corrida do piloto.
  * `broadcast_name` (str): Identificação gráfica de TV (ex.: `"M VERSTAPPEN"`).
  * `full_name` (str): Nome completo do piloto.
  * `name_acronym` (str): Sigla oficial de 3 letras (ex.: `"VER"`, `"HAM"`, `"LEC"`).
  * `team_name` (str): Nome oficial da construtora.
  * `team_colour` (str): Código hexadecimal da cor da equipe (sem o `#`, ex.: `"3671C6"`).
  * `first_name` (str), `last_name` (str): Partes do nome.
  * `headshot_url` (str): URL direta para a foto oficial do piloto.
  * `country_code` (str): Nacionalidade do piloto (código ISO 3 letras).
* **Exemplo de Requisição:**
  ```http
  GET https://api.openf1.org/v1/drivers?session_key=9158
  ```

---

### 3.2 Laps (`/v1/laps`)
Dados detalhados volta a volta para todos os pilotos ou um piloto específico durante uma sessão.

* **Rota:** `GET https://api.openf1.org/v1/laps`
* **Parâmetros de Filtro Comuns:**
  * `session_key` (int ou `latest`): Código da sessão (**recomendado** para limitar o volume de dados).
  * `driver_number` (int): Filtrar por um único piloto.
  * `lap_number` (int ou comparador, ex.: `<=10`): Número da volta.
* **Campos Retornados:**
  * `meeting_key` (int), `session_key` (int): Identificadores de evento e sessão.
  * `driver_number` (int): Número do piloto.
  * `lap_number` (int): Número sequencial da volta.
  * `lap_duration` (float | null): Duração total da volta em segundos (ex.: `72.584`). Retorna `null` em voltas incompletas ou deletadas por limites de pista.
  * `duration_sector_1` (float | null): Tempo do setor 1 em segundos.
  * `duration_sector_2` (float | null): Tempo do setor 2 em segundos.
  * `duration_sector_3` (float | null): Tempo do setor 3 em segundos.
  * `is_pit_out_lap` (bool): `true` se a volta iniciou saindo dos boxes (*out-lap*).
  * `i1_speed` (int): Velocidade no intermediário 1 (km/h).
  * `i2_speed` (int): Velocidade no intermediário 2 (km/h).
  * `st_speed` (int): Velocidade aferida no Speed Trap (km/h).
  * `date_start` (datetime): Timestamp de início da volta.
  * `segments_sector_1`, `segments_sector_2`, `segments_sector_3` (list[int]): Status de cada mini-setor (amarelo, verde, roxo).
* **Exemplo de Requisição:**
  ```http
  GET https://api.openf1.org/v1/laps?session_key=9158&driver_number=1
  ```

---

## 4. Endpoints de Telemetria e Dinâmica de Corrida

### 4.1 Car Data (`/v1/car_data`)
Telemetria de alta frequência dos carros na pista.
* **Rota:** `GET https://api.openf1.org/v1/car_data`
* **Campos Principais:** `rpm`, `speed` (km/h), `n_gear`, `throttle` (0-100%), `brake` (0 ou 100 / booleano), `drs` (código de ativação: 0, 1, 8, 10, 12, 14), `date`.

### 4.2 Location (`/v1/location`)
Coordenadas espaciais tridimensionais do carro no circuito.
* **Rota:** `GET https://api.openf1.org/v1/location`
* **Campos Principais:** `x`, `y`, `z` (coordenadas relativas ao mapa do traçado), `driver_number`, `date`.

### 4.3 Intervals (`/v1/intervals`)
Diferenças de tempo e distâncias entre os competidores durante a corrida.
* **Rota:** `GET https://api.openf1.org/v1/intervals`
* **Campos Principais:** `gap_to_leader` (diferença em segundos ou voltas para o líder), `interval` (diferença para o carro imediatamente à frente), `driver_number`, `date`.

### 4.4 Position (`/v1/position`)
Classificação dos pilotos em pista em tempo real.
* **Rota:** `GET https://api.openf1.org/v1/position`
* **Campos Principais:** `position` (classificação atual: 1, 2, 3...), `driver_number`, `date`.

---

## 5. Endpoints de Estratégia, Pit Lane e Condições

### 5.1 Stints (`/v1/stints`)
Histórico de sequências de voltas completadas com cada conjunto de pneus.
* **Rota:** `GET https://api.openf1.org/v1/stints`
* **Campos Principais:** `stint_number`, `compound` (`SOFT`, `MEDIUM`, `HARD`, `INTERMEDIATE`, `WET`), `tyre_age_at_start` (voltas de uso prévio do pneu), `lap_start`, `lap_end`.

### 5.2 Pit (`/v1/pit`)
Métricas de paradas nos boxes.
* **Rota:** `GET https://api.openf1.org/v1/pit`
* **Campos Principais:** `pit_duration` (tempo de parada estático na área do box), `lap_number`, `date`.

### 5.3 Weather (`/v1/weather`)
Condições meteorológicas registradas na estação da pista.
* **Rota:** `GET https://api.openf1.org/v1/weather`
* **Campos Principais:** `air_temperature` (°C), `track_temperature` (°C), `humidity` (%), `pressure` (mbar), `rainfall` (0 ou 1), `wind_speed` (m/s), `wind_direction` (graus), `date`.

### 5.4 Race Control (`/v1/race_control`)
Notificações e mensagens oficiais emitidas pela direção de prova.
* **Rota:** `GET https://api.openf1.org/v1/race_control`
* **Campos Principais:** `category` (`Flag`, `SafetyCar`, `Drs`, etc.), `flag` (`GREEN`, `YELLOW`, `RED`, `CHEQUERED`, `CLEAR`), `message` (texto completo da mensagem), `scope` (`Track`, `Sector`), `sector`, `date`.

### 5.5 Team Radio (`/v1/team_radio`)
Comunicações de rádio entre engenheiros e pilotos.
* **Rota:** `GET https://api.openf1.org/v1/team_radio`
* **Campos Principais:** `recording_url` (link para o arquivo de áudio em formato .mp3 ou .wav), `driver_number`, `date`.

---

## 6. Boas Práticas e Recomendações Técnicas de Consumo

1. **Uso de Filtros por `session_key`:**
   * Sempre forneça `session_key` ao consultar endpoints com alto volume de registros (ex.: `/v1/laps`, `/v1/car_data`, `/v1/location`), evitando payloads desnecessariamente grandes e lentidão no processamento.
2. **Tratamento de Voltas Incompletas (`lap_duration = null`):**
   * O campo `lap_duration` pode retornar nulo quando o piloto recolhe para os boxes durante a volta, quando ocorre uma bandeira vermelha ou quando a volta é deletada pela direção de prova por violação de limites de pista (*track limits*).
3. **Identificação de Voltas Válidas:**
   * Para rankings de melhores voltas, deve-se descartar voltas com `is_pit_out_lap == true` e garantir que `lap_duration` seja numérico e estritamente positivo.
4. **Política de Cache e Requisições:**
   * Sessões encerradas e temporadas passadas possuem dados estáticos que não sofrem alteração; armazene as respostas em cache para mitigar latência e respeitar os limites de requisições da infraestrutura da API.
