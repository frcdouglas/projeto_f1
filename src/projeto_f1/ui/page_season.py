"""Página 2: Resumo da Temporada (KPIs, Pontuação dos Pilotos e Vencedores por GP)."""

import html

import streamlit as st

from projeto_f1.ingestion.exceptions import OpenF1BaseError
from projeto_f1.processing.formatters import format_points
from projeto_f1.processing.race_summary import select_latest_completed_race
from projeto_f1.processing.season_summary import build_season_summary
from projeto_f1.ui.builders import build_gp_winners_df, build_season_points_chart_data
from projeto_f1.ui.data_loader import (
    load_championship_standings_data,
    load_season_bundle,
)
from projeto_f1.ui.styles import get_flag_column_config, render_kpi_card
from projeto_f1.utils.nationalities import format_flag_img_html


def render_season_page() -> None:
    """Renderiza a Página 2 — Resumo da Temporada."""
    selected_year: int = st.session_state.get("selected_year", 2026)

    st.title(f"🏆 Resumo da Temporada {selected_year}")
    st.caption(
        "Panorama geral do campeonato: andamento do calendário, corridas sprint, "
        "pontuação dos pilotos e histórico de vencedores por Grande Prêmio."
    )

    try:
        with st.spinner(f"Carregando dados da temporada {selected_year}..."):
            bundle = load_season_bundle(selected_year)
    except OpenF1BaseError as exc:
        st.error(f"Erro ao consultar a API OpenF1: {exc}")
        return
    except Exception as exc:
        st.error(f"Erro inesperado ao carregar dados da temporada: {exc}")
        return

    latest_race = select_latest_completed_race(
        meetings=bundle.meetings,
        sessions=bundle.sessions,
        season_results=bundle.season_results,
    )

    championship_drivers = []
    if latest_race is not None:
        _, latest_session = latest_race
        try:
            with st.spinner("Carregando classificação atual do campeonato..."):
                championship_drivers = load_championship_standings_data(
                    latest_session.session_key
                )
        except OpenF1BaseError:
            championship_drivers = []

    summary = build_season_summary(
        year=selected_year,
        meetings=bundle.meetings,
        sessions=bundle.sessions,
        season_results=bundle.season_results,
        championship_drivers=championship_drivers,
        driver_lookup=bundle.driver_lookup,
        session_driver_lookup=bundle.session_driver_lookup,
    )

    # 1. KPIs da Temporada
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        render_kpi_card(
            label="🏁 Corridas (Realizadas / Previstas)",
            value=f"{summary.races_completed} / {summary.races_scheduled}",
            subtitle_html="Grandes Prêmios oficiais",
        )
    with kpi2:
        sprint_value = (
            f"{summary.sprint_races_completed} / {summary.sprint_races_scheduled}"
            if summary.sprint_races_completed < summary.sprint_races_scheduled
            else str(summary.sprint_races_scheduled)
        )
        render_kpi_card(
            label="⚡ Corridas Sprint",
            value=sprint_value,
            subtitle_html="Provas curtas na temporada",
        )
    with kpi3:
        render_kpi_card(
            label="🏆 Vencedores Diferentes",
            value=str(summary.different_winners),
            subtitle_html="Pilotos com vitórias em GPs",
        )
    with kpi4:
        leader_flag_img = format_flag_img_html(
            summary.leader_flag_url, alt=summary.leader_name, width=20
        )
        leader_sub = f"{leader_flag_img}<span>{html.escape(summary.leader_name)}</span>"
        render_kpi_card(
            label="👑 Pontos do Líder",
            value=f"{format_points(summary.leader_points)} pts",
            subtitle_html=leader_sub,
        )

    st.divider()

    # 2. Gráfico de Barras (Esquerda) + Tabela de Vencedores por GP (Direita)
    col_chart, col_table = st.columns([1.1, 1])

    with col_chart:
        st.subheader("📊 Pontuação dos Pilotos no Campeonato")
        if summary.driver_standings:
            chart_df, chart_spec = build_season_points_chart_data(
                summary.driver_standings
            )
            st.vega_lite_chart(chart_df, chart_spec, width="stretch")
        else:
            st.info("Pontuação do campeonato indisponível para esta temporada.")

    with col_table:
        st.subheader("🗓️ Grandes Prêmios e Vencedores")
        if summary.gp_winners:
            winners_df = build_gp_winners_df(summary.gp_winners)
            st.dataframe(
                winners_df,
                width="stretch",
                hide_index=True,
                column_config=get_flag_column_config(),
                height=max(380, len(summary.driver_standings) * 28),
            )
        else:
            st.info("Nenhum Grande Prêmio realizado registrado nesta temporada.")
