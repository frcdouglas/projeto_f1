"""Página 1: Resumo da Última Corrida (Pódio, Destaques, Classificação e Top 5)."""

import html

import streamlit as st

from projeto_f1.domain.analytics import RaceClassificationRow, RaceHighlight
from projeto_f1.ingestion.exceptions import OpenF1BaseError
from projeto_f1.processing.formatters import format_date_br, format_points
from projeto_f1.processing.race_summary import (
    build_driver_lookup,
    build_race_summary,
    find_qualifying_session,
    get_completed_gp_races,
)
from projeto_f1.ui.builders import (
    build_championship_top5_df,
    build_race_classification_df,
)
from projeto_f1.ui.data_loader import load_race_details, load_season_bundle
from projeto_f1.ui.styles import get_flag_column_config
from projeto_f1.utils.nationalities import (
    format_flag_img_html,
    get_country_flag_url,
)


def _render_podium_card(row: RaceClassificationRow) -> None:
    """Renderiza um card individual do pódio com medalha, foto, bandeira e tempo."""
    pos = row.position or 1
    medals = {1: "🥇 1º Lugar", 2: "🥈 2º Lugar", 3: "🥉 3º Lugar"}
    border_colors = {1: "#FFD700", 2: "#C0C0C0", 3: "#CD7F32"}
    offset_classes = {
        1: "f1-podium-first",
        2: "f1-podium-second",
        3: "f1-podium-third",
    }

    medal = medals.get(pos, f"{pos}º")
    border_color = border_colors.get(pos, row.driver.team_colour)
    offset_cls = offset_classes.get(pos, "")

    avatar_html = ""
    if row.driver.headshot_url:
        safe_url = html.escape(row.driver.headshot_url, quote=True)
        safe_alt = html.escape(row.driver.full_name, quote=True)
        avatar_html = (
            f'<img class="f1-podium-avatar" src="{safe_url}" alt="{safe_alt}" />'
        )

    flag_img = format_flag_img_html(
        row.driver.nationality_flag_url, alt=row.driver.nationality_name, width=22
    )
    safe_name = html.escape(row.driver.full_name)
    safe_team = html.escape(row.driver.team_name)
    safe_nat = html.escape(row.driver.nationality_name)
    safe_time = html.escape(row.time_or_gap)
    pts_text = f"+{format_points(row.points)} pts"
    team_color = html.escape(row.driver.team_colour or "#E10600", quote=True)

    card_html = (
        f'<div class="f1-podium-card {offset_cls}" '
        f'style="border-top-color: {border_color};">\n'
        f'  <div class="f1-podium-medal">{medal}</div>\n'
        f"  {avatar_html}\n"
        f'  <div class="f1-podium-driver">{flag_img}{safe_name}</div>\n'
        f'  <div class="f1-podium-team">'
        f'<span style="color: {team_color}; font-weight: 700;">●</span> '
        f"{safe_team} • {safe_nat}</div>\n"
        f'  <div class="f1-podium-time">{safe_time}</div>\n'
        f'  <div class="f1-podium-pts">{pts_text} • '
        f"Largada {html.escape(row.grid_display)}</div>\n"
        "</div>"
    )
    st.markdown(card_html, unsafe_allow_html=True)


def _render_highlight_card(
    icon: str, fallback_title: str, highlight: RaceHighlight | None
) -> None:
    """Renderiza um card de destaque estatístico da corrida."""
    if highlight is None:
        label_text = html.escape(fallback_title)
        st.markdown(
            f'<div class="f1-highlight-card">'
            f'<div class="f1-highlight-label">{icon} {label_text}</div>'
            f'<div class="f1-highlight-value">--</div>'
            f'<div class="f1-highlight-meta">Dado indisponível para esta sessão</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
        return

    border_color = html.escape(highlight.team_colour or "#E10600", quote=True)
    safe_title = html.escape(highlight.title)
    safe_value = html.escape(highlight.value)
    flag_img = format_flag_img_html(
        highlight.driver_flag_url, alt=highlight.driver_name, width=20
    )
    safe_driver = html.escape(highlight.driver_name)
    safe_meta = html.escape(f"{highlight.team_name} • {highlight.detail}")

    card_html = (
        f'<div class="f1-highlight-card" style="border-left-color: {border_color};">\n'
        f'  <div class="f1-highlight-label">{icon} {safe_title}</div>\n'
        f'  <div class="f1-highlight-value">{safe_value}</div>\n'
        f'  <div class="f1-highlight-driver">{flag_img}{safe_driver}</div>\n'
        f'  <div class="f1-highlight-meta">{safe_meta}</div>\n'
        "</div>"
    )
    st.markdown(card_html, unsafe_allow_html=True)


def render_last_race_page() -> None:
    """Renderiza a Página 1 — Resumo da Última Corrida."""
    selected_year: int = st.session_state.get("selected_year", 2026)

    try:
        with st.spinner(f"Carregando dados da temporada {selected_year}..."):
            bundle = load_season_bundle(selected_year)
    except OpenF1BaseError as exc:
        st.error(f"Erro ao consultar a API OpenF1: {exc}")
        return
    except Exception as exc:
        st.error(f"Erro inesperado ao carregar dados da temporada: {exc}")
        return

    completed_races = get_completed_gp_races(
        meetings=bundle.meetings,
        sessions=bundle.sessions,
        season_results=bundle.season_results,
    )

    if not completed_races:
        st.info(
            f"Nenhuma corrida finalizada com resultados oficiais foi encontrada "
            f"para a temporada {selected_year}."
        )
        return

    # Permite consultar outras corridas realizadas, mantendo a última como padrão
    race_labels = [
        f"🏁 {m.meeting_name} ({format_date_br(s.date_start or m.date_start)})"
        for m, s in completed_races
    ]
    default_idx = len(completed_races) - 1
    selected_label = st.sidebar.selectbox(
        "Grande Prêmio exibido",
        options=race_labels,
        index=default_idx,
        help="Por padrão exibe automaticamente a última corrida realizada.",
    )
    selected_idx = race_labels.index(selected_label)
    meeting, race_session = completed_races[selected_idx]

    qualifying_session = find_qualifying_session(bundle.sessions, meeting.meeting_key)

    try:
        with st.spinner(
            f"Carregando telemetria e resultados do {meeting.meeting_name}..."
        ):
            details = load_race_details(
                race_session_key=race_session.session_key,
                meeting_key=meeting.meeting_key,
                qualifying_session_key=(
                    qualifying_session.session_key if qualifying_session else None
                ),
            )
    except OpenF1BaseError as exc:
        st.error(f"Erro ao carregar detalhes da corrida: {exc}")
        return

    driver_lookup = build_driver_lookup(
        bundle.drivers, preferred_session_key=race_session.session_key
    )
    summary = build_race_summary(
        meeting=meeting,
        session=race_session,
        results=details.results,
        starting_grid=details.starting_grid,
        laps=details.laps,
        pit_stops=details.pit_stops,
        championship_drivers=details.championship_drivers,
        driver_lookup=driver_lookup,
        session_driver_lookup=bundle.session_driver_lookup,
    )

    # 1. Título / Banner do Grande Prêmio com bandeira do país sede
    host_flag_url = meeting.country_flag or get_country_flag_url(
        meeting.country_code, width=40
    )
    host_flag_img = format_flag_img_html(
        host_flag_url, alt=meeting.country_name, width=34
    )
    race_date = format_date_br(race_session.date_start or meeting.date_start)
    banner_title = html.escape(f"{meeting.meeting_name} {selected_year}")
    banner_sub = html.escape(
        f"{meeting.circuit_short_name} • {meeting.country_name} • {race_date}"
    )
    st.markdown(
        f'<div class="f1-gp-banner">'
        f'<div class="f1-gp-title">{host_flag_img}<span>{banner_title}</span></div>'
        f'<div class="f1-gp-subtitle">Resumo da Corrida • {banner_sub}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    # 2. Pódio com os 3 primeiros (ordem visual 2º | 1º | 3º)
    st.subheader("🏆 Pódio da Corrida")
    if len(summary.podium) >= 3:
        col_p2, col_p1, col_p3 = st.columns(3)
        with col_p2:
            _render_podium_card(summary.podium[1])
        with col_p1:
            _render_podium_card(summary.podium[0])
        with col_p3:
            _render_podium_card(summary.podium[2])
    elif summary.podium:
        cols = st.columns(len(summary.podium))
        for col, row in zip(cols, summary.podium, strict=False):
            with col:
                _render_podium_card(row)
    else:
        st.info("Dados de pódio indisponíveis para esta corrida.")

    st.divider()

    # 3. Destaques da Corrida
    st.subheader("✨ Destaques da Corrida")
    h_col1, h_col2, h_col3, h_col4 = st.columns(4)
    with h_col1:
        _render_highlight_card(
            "⚡", "Volta Mais Rápida", summary.highlights.fastest_lap
        )
    with h_col2:
        _render_highlight_card("🚀", "Maior Velocidade", summary.highlights.top_speed)
    with h_col3:
        _render_highlight_card(
            "🔧", "Pitstop Mais Rápido", summary.highlights.fastest_pit_stop
        )
    with h_col4:
        _render_highlight_card(
            "📈", "Maior Ganho de Posições", summary.highlights.biggest_gainer
        )

    st.divider()

    flag_config = get_flag_column_config()

    # 4. Tabela de Classificação Completa da Corrida
    st.subheader("📋 Classificação da Corrida")
    if summary.classification:
        classification_df = build_race_classification_df(summary.classification)
        st.dataframe(
            classification_df,
            width="stretch",
            hide_index=True,
            column_config=flag_config,
        )
    else:
        st.info("Classificação oficial não disponível para esta sessão.")

    st.divider()

    # 5. Tabela Top 5 do Campeonato de Pilotos
    st.subheader("🥇 Classificação do Campeonato de Pilotos (Top 5)")
    if summary.championship_top5:
        top5_df = build_championship_top5_df(summary.championship_top5)
        st.dataframe(
            top5_df,
            width="stretch",
            hide_index=True,
            column_config=flag_config,
        )
    else:
        st.info(
            "Classificação do campeonato indisponível na API OpenF1 para esta sessão."
        )
