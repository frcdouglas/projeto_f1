# Guia da API OpenF1

A **API OpenF1** (`https://openf1.org/docs/#api-endpoints`) disponibiliza dados públicos e abertos de cronometragem e telemetria da Fórmula 1 em formato JSON.

---

## 🌐 Características Gerais

- **URL Base:** `https://api.openf1.org/v1`
- **Autenticação:** Aberta (sem necessidade de chaves ou cabeçalhos de autorização).
- **Cobertura:** Sessões oficiais a partir da temporada de 2023.

---

## 📌 Endpoints Utilizados no Projeto

### 1. `/meetings`
Consulta os eventos da temporada:
- **Parâmetros:** `year` (ex.: `2024`), `country_name` (ex.: `Brazil`).
- **Campos Principais:** `meeting_key`, `meeting_name`, `circuit_short_name`, `country_name`, `date_start`.

### 2. `/sessions`
Consulta as sessões de pista pertencentes a um evento:
- **Parâmetros:** `meeting_key`, `session_type` (`Practice`, `Qualifying`, `Race`, `Sprint`).
- **Campos Principais:** `session_key`, `session_name`, `session_type`, `date_start`.

### 3. `/drivers`
Retorna os pilotos participantes de uma sessão:
- **Parâmetros:** `session_key`.
- **Campos Principais:** `driver_number`, `full_name`, `name_acronym`, `team_name`, `team_colour`, `headshot_url`.

### 4. `/laps`
Retorna as voltas registradas na sessão:
- **Parâmetros:** `session_key`, `driver_number` (opcional).
- **Campos Principais:** `lap_number`, `lap_duration`, `duration_sector_1`, `duration_sector_2`, `duration_sector_3`, `is_pit_out_lap`, `st_speed`.

---

## 🛡️ Regras de Consumo e Boas Práticas

1. **Filtro obrigatório por `session_key`:** Evita requisições globais com sobrecarga desnecessária na rede.
2. **Saneamento de `lap_duration`:** A API retorna `null` para voltas que foram canceladas por limites de pista ou quando o carro recolheu para o pit lane.
3. **Descarte de *Out-Laps*:** Voltas com `is_pit_out_lap == true` não representam ritmo de volta rápida real.
4. **Cache em Memória:** Os dados de sessões já concluídas são imutáveis e cacheados localmente.
