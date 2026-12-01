"""Camada de carregamento com cache para dados da temporada na API OpenF1."""

from dataclasses import dataclass

import streamlit as st

from projeto_f1.domain.analytics import DriverIdentity
from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.results import (
    ChampionshipDriver,
    PitStop,
    SessionResult,
    StartingGridEntry,
)
from projeto_f1.domain.session import Session
from projeto_f1.ingestion.client import OpenF1Client
from projeto_f1.ingestion.exceptions import OpenF1APIError
from projeto_f1.processing.fastest_laps import extract_best_lap_from_laps
from projeto_f1.processing.race_summary import (
    build_driver_lookup,
    build_session_driver_lookup,
    is_grand_prix_meeting,
)


@dataclass(frozen=True)
class SeasonBundle:
    """Pacote consolidado em cache com os dados base de uma temporada."""

    year: int
    meetings: list[Meeting]
    sessions: list[Session]
    season_results: list[SessionResult]
    drivers: list[Driver]
    driver_lookup: dict[int, DriverIdentity]
    session_driver_lookup: dict[tuple[int, int], DriverIdentity]


@dataclass(frozen=True)
class RaceDetailsBundle:
    """Pacote detalhado de uma corrida específica para a Página 1."""

    results: list[SessionResult]
    starting_grid: list[StartingGridEntry]
    laps: list[Lap]
    pit_stops: list[PitStop]
    championship_drivers: list[ChampionshipDriver]


@st.cache_data(ttl=3600, show_spinner=False)
def load_season_bundle(year: int) -> SeasonBundle:
    """Carrega meetings, sessões, resultados e pilotos da temporada em lote."""
    with OpenF1Client() as client:
        meetings = client.get_meetings(year=year)
        sessions = client.get_sessions_by_year(year=year)

        gp_keys = [m.meeting_key for m in meetings if is_grand_prix_meeting(m)]
        all_keys = gp_keys or [m.meeting_key for m in meetings]

        season_results: list[SessionResult] = []
        drivers: list[Driver] = []
        if all_keys:
            min_mk = min(all_keys)
            max_mk = max(all_keys)
            season_results = client.get_session_results(
                min_meeting_key=min_mk,
                max_meeting_key=max_mk,
            )
            drivers = client.get_drivers_by_meeting_range(
                min_meeting_key=min_mk,
                max_meeting_key=max_mk,
            )

    return SeasonBundle(
        year=year,
        meetings=meetings,
        sessions=sessions,
        season_results=season_results,
        drivers=drivers,
        driver_lookup=build_driver_lookup(drivers),
        session_driver_lookup=build_session_driver_lookup(drivers),
    )


@st.cache_data(ttl=3600, show_spinner=False)
def load_championship_standings_data(session_key: int) -> list[ChampionshipDriver]:
    """Carrega a classificação do campeonato após a sessão informada."""
    with OpenF1Client() as client:
        return client.get_championship_drivers(session_key=session_key)


@st.cache_data(ttl=3600, show_spinner=False)
def load_race_details(
    race_session_key: int,
    meeting_key: int,
    qualifying_session_key: int | None,
) -> RaceDetailsBundle:
    """Carrega resultados, grid, voltas, pit stops e campeonato da corrida."""
    with OpenF1Client() as client:
        results = client.get_session_results(session_key=race_session_key)

        starting_grid: list[StartingGridEntry] = []
        if qualifying_session_key is not None:
            starting_grid = client.get_starting_grid(session_key=qualifying_session_key)
        if not starting_grid:
            starting_grid = client.get_starting_grid(meeting_key=meeting_key)

        try:
            laps = client.get_laps(session_key=race_session_key)
        except OpenF1APIError as exc:
            if exc.status_code == 404:
                laps = []
            else:
                raise

        pit_stops = client.get_pit_stops(session_key=race_session_key)
        championship_drivers = client.get_championship_drivers(
            session_key=race_session_key
        )

    return RaceDetailsBundle(
        results=results,
        starting_grid=starting_grid,
        laps=laps,
        pit_stops=pit_stops,
        championship_drivers=championship_drivers,
    )


@st.cache_data(ttl=3600, show_spinner=False)
def load_race_fastest_lap(session_key: int) -> Lap | None:
    """Carrega e extrai apenas a volta mais rápida válida de uma corrida."""
    with OpenF1Client() as client:
        try:
            laps = client.get_laps(session_key=session_key, is_pit_out_lap=False)
        except OpenF1APIError as exc:
            if exc.status_code == 404:
                return None
            raise
    return extract_best_lap_from_laps(laps)
