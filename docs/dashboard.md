# Guia do Dashboard

O **F1 Dashboard** organiza a análise da Fórmula 1 em **3 páginas interativas** acessíveis pela barra lateral (`st.navigation`), compartilhando um seletor global de **Temporada (Ano)** com dados a partir de 2023.

!!! info "Bandeiras Gráficas Multiplataforma"
    Em todos os componentes que exibem nacionalidade — banners, cards de pódio, destaques, tabelas (`ImageColumn`) e gráfico de barras (Vega-Lite `image` mark) — o dashboard renderiza **bandeiras gráficas PNG** via FlagCDN (`flagcdn.com`), garantindo exibição consistente inclusive no Windows (onde emojis regionais aparecem apenas como letras).

---

## Página 1 — Última Corrida

A página inicial carrega automaticamente a **última corrida oficial realizada** na temporada selecionada (ignorando corridas futuras sem resultados e eventos cancelados). Na barra lateral, um seletor auxiliar permite inspecionar qualquer outro Grande Prêmio já disputado na mesma temporada.

### Blocos exibidos

1. **Banner do Grande Prêmio:** exibe a bandeira do país sede, nome oficial do GP, temporada, circuito e data no padrão brasileiro (`DD/MM/AAAA`).
2. **Pódio da Corrida:** layout visual em 3 colunas (`2º` | `1º` em destaque | `3º`) contendo medalha, foto oficial do piloto (`headshot_url`), bandeira ao lado do nome, equipe com cor oficial, nacionalidade, tempo total/diferença, pontos conquistados e posição de largada.
3. **Destaques da Corrida (4 cards):**

| Destaque | Critério de Cálculo | Origem OpenF1 |
| :--- | :--- | :--- |
| **Volta Mais Rápida** | Menor `lap_duration` válida (`is_pit_out_lap = false` e `> 0`) | `/v1/laps` |
| **Maior Velocidade** | Maior `st_speed` registrada (fallback para `i1_speed` / `i2_speed`) | `/v1/laps` |
| **Pitstop Mais Rápido** | Menor `stop_duration` estacionária (fallback para `pit_duration` / `lane_duration` em 2023) | `/v1/pit` |
| **Maior Ganho de Posições** | Maior diferença `largada - chegada` entre pilotos que finalizaram a prova | `/v1/starting_grid` + `/v1/session_result` |

4. **Classificação Completa da Corrida:** tabela com `Posição`, `Piloto`, bandeira gráfica (`Bandeira`), `Nacionalidade`, `Equipe`, `Largada`, `Posições Ganhas`, `Tempo / Diferença`, `Pontos` e `Situação` (`Finalizou`, `DNF`, `DNS` ou `DSQ`).
5. **Classificação do Campeonato (Top 5):** os 5 primeiros colocados do Mundial de Pilotos após o término da prova selecionada (`/v1/championship_drivers`).

---

## Página 2 — Resumo da Temporada

Apresenta o panorama consolidado do campeonato escolhido.

### Indicadores no Topo (KPIs)

* **Corridas (Realizadas / Previstas):** contabiliza exclusivamente Grandes Prêmios oficiais, desconsiderando testes de pré-temporada (`Pre-Season Testing`) e eventos com `is_cancelled = true`.
* **Corridas Sprint:** total de corridas Sprint realizadas/previstas na temporada.
* **Vencedores Diferentes:** número de pilotos distintos que venceram ao menos um Grande Prêmio.
* **Pontos do Líder:** pontuação atual do líder do campeonato acompanhada de bandeira gráfica e nome completo.

### Visualizações Lado a Lado

* **Esquerda — Gráfico de Pontuação dos Pilotos (Vega-Lite):**
  * Barras horizontais ordenadas estritamente pela classificação oficial do campeonato.
  * Cada barra utiliza a **cor hexadecimal oficial da escuderia** (`team_colour`).
  * Eixo vertical com **sigla oficial de 3 letras** (`ANT`, `VER`, `RUS`, `BOR`, ...) acompanhada da **bandeira gráfica** ao lado do nome.
  * **Rótulos de dados em branco (`#FFFFFF`)** à direita de cada barra e tooltip interativo com posição, nome completo, nacionalidade, equipe e pontos.
* **Direita — Grandes Prêmios e Vencedores:**
  * Tabela cronológica com `GP`, `Data`, `Vencedor`, bandeira gráfica (`Bandeira`), `Nacionalidade` e `Equipe` (respeitando a equipe pela qual o piloto correu naquela etapa específica).

---

## Página 3 — Voltas Mais Rápidas

Consolida as voltas mais rápidas registradas ao longo da temporada, **contabilizando exclusivamente Grandes Prêmios oficiais** (exclui testes de pré-temporada, corridas Sprint, Classificação Sprint e eventos cancelados).

### Filtro de Sessões

Um seletor múltiplo permite escolher quais categorias entram no cálculo e na tabela:

| Categoria | Estado Padrão | Fonte dos Tempos |
| :--- | :---: | :--- |
| **GP (Corrida)** | :material-check-circle: Selecionado | `/v1/laps?is_pit_out_lap=false` (cache por corrida + barra de progresso) |
| **Classificação** | Opcional | `/v1/session_result` (menor tempo válido entre Q1, Q2 e Q3 de todos os pilotos) |
| **Treino Livre** | Opcional | `/v1/session_result` de `Practice 1`, `Practice 2` e `Practice 3` |

### Resumo e Tabela

* **Resumo superior:** exibe o piloto (ou pilotos empatados) com o **maior número de voltas mais rápidas**, total de sessões analisadas, quantidade de pilotos diferentes e a volta mais rápida absoluta registrada no recorte, além de um painel expansível com o ranking completo por piloto.
* **Tabela principal:** apresenta `GP`, `Sessão` (exibida automaticamente quando Classificação e/ou Treino Livre estão selecionados), `Piloto`, bandeira gráfica (`Bandeira`), `Nacionalidade`, `Equipe` e `Tempo de Volta` (`M:SS.mmm`).
