"""Página 3: Voltas Mais Rápidas da Temporada por Grande Prêmio."""

import html

import streamlit as st

from projeto_f1.domain.lap import Lap
from projeto_f1.ingestion.exceptions import OpenF1BaseError
from projeto_f1.processing.fastest_laps import (
    ALL_FASTEST_LAP_CATEGORIES,
    CATEGORY_GP,
    build_season_fastest_laps,
    summarize_fastest_laps,
)
from projeto_f1.processing.race_summary import get_completed_gp_races
from projeto_f1.ui.builders import (
    build_fastest_lap_ranking_df,
    build_fastest_laps_df,
)
from projeto_f1.ui.data_loader import load_race_fastest_lap, load_season_bundle
from projeto_f1.ui.styles import get_flag_column_config, render_kpi_card
from projeto_f1.utils.nationalities import format_flag_img_html


def _load_all_race_fastest_laps(
    race_sessions: list[tuple[str, int]],
) -> dict[int, Lap | None]:
    """Carrega a volta mais rápida de cada GP realizado com barra de progresso."""
    results: dict[int, Lap | None] = {}
    if not race_sessions:
        return results

    progress_slot = st.empty()
    progress_bar = progress_slot.progress(
        0, text="Carregando voltas mais rápidas dos Grandes Prêmios..."
    )
    total = len(race_sessions)

    for idx, (gp_name, session_key) in enumerate(race_sessions, start=1):
        progress_bar.progress(
            idx / total,
            text=f"Carregando volta mais rápida ({idx}/{total}): {gp_name}...",
        )
        try:
            results[session_key] = load_race_fastest_lap(session_key)
        except OpenF1BaseError:
            results[session_key] = None

    progress_slot.empty()
    return results


def render_fastest_laps_page() -> None:
    """Renderiza a Página 3 — Voltas Mais Rápidas da Temporada por GP."""
    selected_year: int = st.session_state.get("selected_year", 2026)

    st.title(f"⚡ Voltas Mais Rápidas da Temporada {selected_year}")
    st.caption(
        "Contabiliza apenas Grandes Prêmios oficiais (exclui testes de pré-temporada, "
        "corridas sprint e eventos cancelados)."
    )

    selected_categories = st.multiselect(
        "Sessões incluídas na análise",
        options=ALL_FASTEST_LAP_CATEGORIES,
        default=[CATEGORY_GP],
        help=(
            "Por padrão exibe apenas as voltas mais rápidas dos Grandes Prêmios "
            "(Corrida). Você pode adicionar Classificação e/ou Treino Livre."
        ),
    )

    if not selected_categories:
        st.warning(
            "Selecione ao menos um tipo de sessão (GP, Classificação ou Treino)."
        )
        return

    try:
        with st.spinner(f"Carregando dados da temporada {selected_year}..."):
            bundle = load_season_bundle(selected_year)
    except OpenF1BaseError as exc:
        st.error(f"Erro ao consultar a API OpenF1: {exc}")
        return
    except Exception as exc:
        st.error(f"Erro inesperado ao carregar dados da temporada: {exc}")
        return

    race_fastest_laps: dict[int, Lap | None] = {}
    if CATEGORY_GP in selected_categories:
        completed_races = get_completed_gp_races(
            meetings=bundle.meetings,
            sessions=bundle.sessions,
            season_results=bundle.season_results,
        )
        race_sessions = [(m.meeting_name, s.session_key) for m, s in completed_races]
        race_fastest_laps = _load_all_race_fastest_laps(race_sessions)

    rows = build_season_fastest_laps(
        meetings=bundle.meetings,
        sessions=bundle.sessions,
        season_results=bundle.season_results,
        race_fastest_laps_by_session=race_fastest_laps,
        driver_lookup=bundle.driver_lookup,
        selected_categories=selected_categories,
        session_driver_lookup=bundle.session_driver_lookup,
    )

    if not rows:
        st.info(
            "Nenhuma volta mais rápida encontrada para os filtros selecionados "
            f"na temporada {selected_year}."
        )
        return

    summary = summarize_fastest_laps(rows)

    # 1. Resumo: quem teve maior número de voltas mais rápidas (com bandeiras reais)
    leaders_html = " / ".join(
        f"{format_flag_img_html(d.nationality_flag_url, d.nationality_name, width=18)}"
        f"<span>{html.escape(d.full_name)}</span>"
        for d in summary.leaders
    )
    plural = "volta" if summary.max_count == 1 else "voltas"

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        render_kpi_card(
            label="🥇 Maior nº de Voltas Mais Rápidas",
            value=f"{summary.max_count} {plural}",
            subtitle_html=leaders_html,
        )
    with kpi2:
        render_kpi_card(
            label="🏁 Sessões Analisadas",
            value=str(summary.total_sessions),
            subtitle_html="Grandes Prêmios oficiais",
        )
    with kpi3:
        render_kpi_card(
            label="👤 Pilotos Diferentes",
            value=str(summary.different_drivers),
            subtitle_html="Com melhor volta registrada",
        )
    with kpi4:
        if summary.absolute_fastest is not None:
            abs_row = summary.absolute_fastest
            abs_flag = format_flag_img_html(
                abs_row.driver.nationality_flag_url,
                alt=abs_row.driver.nationality_name,
                width=18,
            )
            abs_sub = (
                f"{abs_flag}<span>"
                f"{html.escape(abs_row.driver.name_acronym)} • "
                f"{html.escape(abs_row.gp_name)}</span>"
            )
            render_kpi_card(
                label="⏱️ Menor Tempo Registrado",
                value=abs_row.formatted_time,
                subtitle_html=abs_sub,
            )

    flag_config = get_flag_column_config()

    st.markdown("")
    with st.expander("📊 Ranking de Pilotos por Quantidade de Voltas Mais Rápidas"):
        ranking_df = build_fastest_lap_ranking_df(summary.driver_counts)
        st.dataframe(
            ranking_df,
            width="stretch",
            hide_index=True,
            column_config=flag_config,
        )

    st.divider()

    # 2. Tabela principal por GP (e sessão quando Classificação/Treino incluídos)
    include_session_col = selected_categories != [CATEGORY_GP]
    st.subheader("📋 Melhores Voltas por Grande Prêmio")
    table_df = build_fastest_laps_df(rows, include_session_column=include_session_col)
    st.dataframe(
        table_df,
        width="stretch",
        hide_index=True,
        column_config=flag_config,
    )
