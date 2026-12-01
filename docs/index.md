# F1 Dashboard

Aplicação analítica multipágina desenvolvida em **Streamlit** que consome dados oficiais da **API OpenF1** para acompanhar cada temporada da Fórmula 1 a partir de 2023 — combinando resumo completo da última corrida, panorama da temporada e ranking de voltas mais rápidas por Grande Prêmio.

!!! tip "Acesso Rápido"
    Para subir o dashboard localmente em segundos:
    ```bash
    poetry install
    poetry run task run
    ```
    Acesse em **`http://localhost:8501`** e navegue entre as 3 páginas pela barra lateral.

---

## :material-view-dashboard: Visão Geral das Páginas

<div class="grid cards" markdown>

-   :material-flag-checkered:{ .lg .middle } **Página 1 — Última Corrida**

    ---

    Resumo completo do GP mais recente da temporada com pódio visual, 4 destaques da prova (volta mais rápida, velocidade máxima, pitstop mais rápido e maior ganho de posições), tabela de classificação completa com bandeiras e Top 5 do campeonato.

    [:octicons-arrow-right-24: Explorar guia da página](dashboard.md#pagina-1-ultima-corrida)

-   :material-trophy:{ .lg .middle } **Página 2 — Resumo da Temporada**

    ---

    KPIs do calendário (corridas realizadas/previstas, corridas sprint, vencedores diferentes e pontos do líder), gráfico de barras horizontal com a pontuação dos pilotos, bandeiras e cores oficiais das equipes, além da tabela de vencedores por GP.

    [:octicons-arrow-right-24: Explorar guia da página](dashboard.md#pagina-2-resumo-da-temporada)

-   :material-lightning-bolt:{ .lg .middle } **Página 3 — Voltas Mais Rápidas**

    ---

    Análise focada exclusivamente em Grandes Prêmios oficiais, destacando quem acumulou mais voltas mais rápidas e oferecendo filtro dinâmico para **GP (Corrida)** (padrão), **Classificação** e **Treino Livre**.

    [:octicons-arrow-right-24: Explorar guia da página](dashboard.md#pagina-3-voltas-mais-rapidas)

-   :material-cog-sync:{ .lg .middle } **Engenharia, Testes & CI**

    ---

    Arquitetura em camadas (`src/` layout), validação estrita com Pydantic v2, cobertura automatizada acima de 70%, linting com Ruff e pipeline paralela no GitHub Actions.

    [:octicons-arrow-right-24: Ver arquitetura e CI](desenvolvimento.md#integracao-continua-github-actions)

</div>

---

## :material-layers-triple: Stack Tecnológica

| Camada | Tecnologia | Responsabilidade |
| :--- | :--- | :--- |
| **Runtime** | Python `3.14` (`.python-version`) | Execução tipada com suporte a `>=3.12,<4.0` |
| **Dependências** | Poetry `2.x` (`.venv` local) | Isolamento determinístico via `poetry.lock` |
| **Interface Web** | Streamlit + Vega-Lite | Navegação multipágina (`st.navigation`), tabelas com imagens e gráficos |
| **Domínio & Validação** | Pydantic v2 | Modelagem estrita e sanitização defensiva de payloads JSON |
| **Ingestão HTTP** | HTTPX | Consultas em lote, espaçamento de requisições e retry para `429` |
| **Dados Tabulares** | Pandas | Construção pura e testável de DataFrames para as 3 páginas |
| **Qualidade** | Ruff | Linter e formatador único configurado no `pyproject.toml` |
| **Testes** | Pytest + Pytest-Cov | Suíte unitária com meta mínima de cobertura de **50%** |
| **CI/CD** | GitHub Actions | Pipeline com 3 jobs paralelos (`quality`, `test`, `docs`) |
| **Documentação** | MkDocs Material | Site técnico estático com busca, abas e diagramas Mermaid |

---

## :material-compass: Mapa da Documentação

| Seção | Conteúdo |
| :--- | :--- |
| **[Guia do Dashboard](dashboard.md)** | Regras de negócio, métricas, gráficos e tabelas de cada uma das 3 páginas |
| **[Arquitetura](arquitetura.md)** | Diagramas de camadas e sequência, organização do pacote `src/projeto_f1/` e decisões técnicas |
| **[Integração OpenF1](api_openf1.md)** | Os 8 endpoints consumidos, exemplos de payloads, estratégias de cache e tratamento de exceções reais |
| **[Desenvolvimento & CI](desenvolvimento.md)** | Setup local, atalhos Taskipy, qualidade de código, cobertura e detalhamento da pipeline no GitHub Actions |
