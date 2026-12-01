"""Aplicação Web Interativa F1 Dashboard multipágina desenvolvida em Streamlit."""

import streamlit as st

from projeto_f1.ui.page_fastest_laps import render_fastest_laps_page
from projeto_f1.ui.page_last_race import render_last_race_page
from projeto_f1.ui.page_season import render_season_page
from projeto_f1.ui.styles import inject_custom_styles
from projeto_f1.utils.config import PAGE_ICON, PAGE_TITLE, get_available_years


def main() -> None:
    """Inicializa a aplicação Streamlit e coordena a navegação das 3 páginas."""
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_styles()

    st.sidebar.header("🏎️ F1 Dashboard")
    available_years = get_available_years()
    st.sidebar.selectbox(
        "Temporada (Ano)",
        options=available_years,
        index=0,
        key="selected_year",
    )

    pages = [
        st.Page(
            render_last_race_page,
            title="Última Corrida",
            icon="🏁",
            url_path="ultima-corrida",
            default=True,
        ),
        st.Page(
            render_season_page,
            title="Resumo da Temporada",
            icon="🏆",
            url_path="temporada",
        ),
        st.Page(
            render_fastest_laps_page,
            title="Voltas Mais Rápidas",
            icon="⚡",
            url_path="voltas-mais-rapidas",
        ),
    ]

    current_page = st.navigation(pages, position="sidebar")
    current_page.run()


if __name__ == "__main__":
    main()
