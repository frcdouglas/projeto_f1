"""Aplicação Web Interativa F1 Dashboard desenvolvida em Streamlit."""

import pandas as pd
import streamlit as st

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import EnrichedLap, Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.session import Session
from projeto_f1.ingestion.client import OpenF1Client
from projeto_f1.ingestion.exceptions import OpenF1BaseError
from projeto_f1.processing.formatters import format_speed
from projeto_f1.processing.ranking import calculate_top_laps
from projeto_f1.utils.config import PAGE_ICON, PAGE_TITLE, get_available_years
from projeto_f1.utils.logger import get_logger

logger = get_logger(__name__)


# -----------------------------------------------------------------------------
# Cache de dados da API OpenF1
# -----------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner=False)
def load_meetings(year: int) -> list[Meeting]:
    """Carrega todos os eventos (meetings) de um ano com cache de 1 hora."""
    with OpenF1Client() as client:
        return client.get_meetings(year=year)


@st.cache_data(ttl=3600, show_spinner=False)
def load_sessions(meeting_key: int) -> list[Session]:
    """Carrega as sessões de um evento com cache de 1 hora."""
    with OpenF1Client() as client:
        return client.get_sessions(meeting_key=meeting_key)


@st.cache_data(ttl=3600, show_spinner=False)
def load_session_details(session_key: int) -> tuple[list[Lap], list[Driver]]:
    """Carrega voltas e pilotos de uma sessão com cache de 1 hora."""
    with OpenF1Client() as client:
        laps = client.get_laps(session_key=session_key)
        drivers = client.get_drivers(session_key=session_key)
        return laps, drivers


# -----------------------------------------------------------------------------
# Renderizadores de Componentes Visuais
# -----------------------------------------------------------------------------
def inject_custom_styles() -> None:
    """Aplica estilos CSS customizados para estética profissional e fluida."""
    st.markdown(
        """
        <style>
            .f1-card {
                border-radius: 10px;
                padding: 16px;
                margin-bottom: 12px;
                background-color: var(--secondary-background-color);
                border-left: 6px solid #e10600;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }
            .f1-pos-badge {
                font-size: 1.4rem;
                font-weight: 800;
                margin-right: 8px;
            }
            .f1-driver-title {
                font-size: 1.2rem;
                font-weight: 700;
                margin: 0;
            }
            .f1-team-subtitle {
                font-size: 0.9rem;
                color: gray;
                margin: 0;
            }
            .f1-time-highlight {
                font-size: 1.5rem;
                font-weight: 800;
                color: #e10600;
            }
            .f1-gap {
                font-size: 0.9rem;
                font-weight: 600;
            }
            .sector-box {
                background: rgba(128, 128, 128, 0.15);
                border-radius: 6px;
                padding: 6px 10px;
                text-align: center;
                font-size: 0.85rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_top_lap_card(item: EnrichedLap) -> None:
    """Renderiza o card de telemetria individual de uma volta do Top 5."""
    team_color = item.driver.team_colour or "#e10600"
    pos_icons = {1: "🥇", 2: "🥈", 3: "🥉"}
    pos_display = pos_icons.get(item.position, f"#{item.position}")
    gap_color = "#28a745" if item.position == 1 else "gray"

    driver_badge = (
        f'<span style="background-color: {team_color}; color: white; '
        f'padding: 2px 6px; border-radius: 4px; font-size: 0.75rem;">'
        f"{item.driver.name_acronym}</span>"
    )
    driver_info = (
        f'<div class="f1-team-subtitle">{item.driver.team_name} • '
        f"Carro #{item.driver_number} • Volta {item.lap_number}</div>"
    )

    card_html = (
        f'<div class="f1-card" style="border-left-color: {team_color};">\n'
        '    <div style="display: flex; justify-content: space-between; '
        'align-items: center; flex-wrap: wrap;">\n'
        '        <div style="display: flex; align-items: center; gap: 12px;">\n'
        f'            <span class="f1-pos-badge">{pos_display}</span>\n'
        "            <div>\n"
        f'                <div class="f1-driver-title">{item.driver.full_name} '
        f"{driver_badge}</div>\n"
        f"                {driver_info}\n"
        "            </div>\n"
        "        </div>\n"
        '        <div style="text-align: right; min-width: 140px;">\n'
        f'            <div class="f1-time-highlight">{item.formatted_time}</div>\n'
        f'            <div class="f1-gap" style="color: {gap_color};">'
        f"{item.gap_to_leader}</div>\n"
        "        </div>\n"
        "    </div>\n"
        '    <div style="display: grid; grid-template-columns: repeat(auto-fit, '
        'minmax(90px, 1fr)); gap: 8px; margin-top: 12px;">\n'
        f'        <div class="sector-box"><b>Setor 1</b><br>{item.s1_formatted}</div>\n'
        f'        <div class="sector-box"><b>Setor 2</b><br>{item.s2_formatted}</div>\n'
        f'        <div class="sector-box"><b>Setor 3</b><br>{item.s3_formatted}</div>\n'
        f'        <div class="sector-box"><b>Speed Trap</b><br>'
        f"{format_speed(item.st_speed)}</div>\n"
        "    </div>\n"
        "</div>"
    )
    st.markdown(card_html, unsafe_allow_html=True)


def render_comparison_chart(top_laps: list[EnrichedLap]) -> None:
    """Exibe gráfico interativo comparando os tempos de setores do Top 5."""
    st.subheader("📊 Comparativo de Setores (Top 5)")

    chart_data: list[dict[str, str | float]] = []
    for item in top_laps:
        if (
            item.duration_sector_1 is not None
            and item.duration_sector_2 is not None
            and item.duration_sector_3 is not None
        ):
            chart_data.append(
                {
                    "Piloto": f"{item.position}º {item.driver.name_acronym}",
                    "Setor 1 (s)": round(item.duration_sector_1, 3),
                    "Setor 2 (s)": round(item.duration_sector_2, 3),
                    "Setor 3 (s)": round(item.duration_sector_3, 3),
                }
            )

    if chart_data:
        df = pd.DataFrame(chart_data).set_index("Piloto")
        st.bar_chart(df, height=320)
    else:
        st.info("Tempos de setores detalhados não disponíveis para esta sessão.")


def format_meeting_label(meeting: Meeting) -> str:
    """Retorna identificação visual diferenciando Grandes Prêmios de testes."""
    is_test = "testing" in meeting.meeting_name.lower()
    tag = "🧪 [Testes]" if is_test else "🏆 [GP]"
    return (
        f"{tag} {meeting.country_name} — "
        f"{meeting.meeting_name} ({meeting.circuit_short_name})"
    )


def format_session_label(session: Session) -> str:
    """Retorna nome amigável em português para a sessão com ícone oficial."""
    translations = {
        "Practice 1": "Treino Livre 1 (FP1)",
        "Practice 2": "Treino Livre 2 (FP2)",
        "Practice 3": "Treino Livre 3 (FP3)",
        "Qualifying": "Classificação Oficial",
        "Race": "Grande Prêmio (Corrida)",
        "Sprint": "Corrida Sprint",
        "Sprint Qualifying": "Classificação Sprint",
        "Sprint Shootout": "Classificação Sprint",
        "Day 1": "Dia 1 de Testes",
        "Day 2": "Dia 2 de Testes",
        "Day 3": "Dia 3 de Testes",
    }
    translated = translations.get(session.session_name, session.session_name)
    icons = {
        "Race": "🏁",
        "Qualifying": "⏱️",
        "Sprint": "⚡",
        "Practice": "🔧",
    }
    icon = icons.get(session.session_type, "🏎️")
    return f"{icon} {translated}"


# -----------------------------------------------------------------------------
# Ponto de Entrada Principal (Main)
# -----------------------------------------------------------------------------
def main() -> None:
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_styles()

    st.title("🏎️ F1 Dashboard — Top 5 Voltas Mais Rápidas")
    st.markdown(
        "Consulte e analise as voltas mais rápidas por circuito e sessão oficial "
        "da Fórmula 1 utilizando dados em tempo real da **OpenF1**."
    )

    # 1. Filtros da Barra Lateral
    st.sidebar.header("🔍 Filtros de Consulta")

    available_years = get_available_years()
    selected_year = st.sidebar.selectbox("Temporada (Ano)", available_years, index=0)

    try:
        with st.spinner("Carregando Grandes Prêmios da temporada..."):
            meetings = load_meetings(selected_year)
    except OpenF1BaseError as exc:
        st.error(f"Erro ao consultar eventos da temporada: {exc}")
        return
    except Exception as exc:
        st.error(f"Erro inesperado ao consultar a API: {exc}")
        return

    if not meetings:
        st.warning(
            f"Nenhum evento registrado encontrado para o ano de {selected_year}."
        )
        return

    sorted_meetings = sorted(meetings, key=lambda x: str(x.date_start or ""))
    default_meeting_idx = 0
    for idx, m in enumerate(sorted_meetings):
        if "testing" not in m.meeting_name.lower():
            default_meeting_idx = idx
            break

    meeting_options = {format_meeting_label(m): m for m in sorted_meetings}
    selected_meeting_label = st.sidebar.selectbox(
        "Grande Prêmio / Circuito",
        list(meeting_options.keys()),
        index=default_meeting_idx,
    )
    selected_meeting = meeting_options[selected_meeting_label]

    try:
        with st.spinner("Carregando sessões do Grande Prêmio..."):
            sessions = load_sessions(selected_meeting.meeting_key)
    except OpenF1BaseError as exc:
        st.error(f"Erro ao consultar sessões do evento: {exc}")
        return

    if not sessions:
        st.warning("Nenhuma sessão cadastrada para este Grande Prêmio.")
        return

    session_order = {"Race": 1, "Qualifying": 2, "Sprint": 3, "Practice": 4}
    sorted_sessions = sorted(
        sessions,
        key=lambda s: (
            session_order.get(s.session_type, 5),
            str(s.date_start or ""),
        ),
    )
    session_options = {format_session_label(s): s for s in sorted_sessions}
    selected_session_label = st.sidebar.selectbox(
        "Sessão de Pista", list(session_options.keys()), index=0
    )
    selected_session = session_options[selected_session_label]

    deduplicate = st.sidebar.checkbox(
        "Apenas melhor volta de cada piloto",
        value=True,
        help="Exibe a volta mais rápida individual de pilotos distintos.",
    )

    # 2. Informações do Circuito e Sessão
    col_info1, col_info2, col_info3, col_info4 = st.columns(4)
    with col_info1:
        st.metric(label="Circuito", value=selected_meeting.circuit_short_name)
    with col_info2:
        st.metric(label="País", value=selected_meeting.country_name)
    with col_info3:
        st.metric(label="Sessão", value=selected_session.session_name)
    with col_info4:
        st.metric(
            label="Tipo de Pista", value=selected_meeting.circuit_type or "Oficial"
        )

    st.divider()

    # 3. Carregamento e Processamento das Voltas
    try:
        with st.spinner("Buscando e processando telemetria das voltas..."):
            laps, drivers = load_session_details(selected_session.session_key)
    except OpenF1BaseError as exc:
        st.error(f"Falha ao carregar registros de voltas e pilotos: {exc}")
        return

    if not laps:
        st.info("Nenhuma volta foi registrada nesta sessão até o momento.")
        return

    top_5 = calculate_top_laps(
        laps=laps,
        drivers=drivers,
        limit=5,
        deduplicate_by_driver=deduplicate,
    )

    if not top_5:
        st.warning(
            "Nenhuma volta válida encontrada para esta sessão "
            "(descarte por saída de box ou cancelamento de limites de pista)."
        )
        return

    # 4. Exibição dos Cards de Ranking
    st.subheader(f"🏆 Top 5 Voltas Mais Rápidas — {selected_session.session_name}")
    for item in top_5:
        render_top_lap_card(item)

    st.divider()

    # 5. Gráfico Comparativo
    render_comparison_chart(top_5)

    # 6. Tabela Completa para Inspeção
    with st.expander("🔍 Ver Tabela de Dados Completa"):
        table_rows = [
            {
                "Posição": f"{item.position}º",
                "Piloto": item.driver.full_name,
                "Sigla": item.driver.name_acronym,
                "Escuderia": item.driver.team_name,
                "Número": item.driver_number,
                "Volta Nº": item.lap_number,
                "Tempo Total": item.formatted_time,
                "Gap": item.gap_to_leader,
                "Setor 1": item.s1_formatted,
                "Setor 2": item.s2_formatted,
                "Setor 3": item.s3_formatted,
                "Speed Trap": format_speed(item.st_speed),
            }
            for item in top_5
        ]
        st.dataframe(pd.DataFrame(table_rows), use_container_width=True)


if __name__ == "__main__":
    main()
