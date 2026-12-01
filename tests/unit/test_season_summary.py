"""Testes unitários para o resumo da temporada (Página 2)."""

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.results import ChampionshipDriver, SessionResult
from projeto_f1.domain.session import Session
from projeto_f1.processing.race_summary import (
    build_driver_lookup,
    build_session_driver_lookup,
)
from projeto_f1.processing.season_summary import build_season_summary


def _season_fixtures() -> (
    tuple[list[Meeting], list[Session], list[SessionResult], list[Driver]]
):
    meetings = [
        Meeting(
            meeting_key=1304,
            meeting_name="Pre-Season Testing",
            circuit_key=63,
            circuit_short_name="Sakhir",
            country_name="Bahrain",
        ),
        Meeting(
            meeting_key=1279,
            meeting_name="Australian Grand Prix",
            circuit_key=10,
            circuit_short_name="Melbourne",
            country_name="Australia",
            date_start="2026-03-08T04:00:00+00:00",
        ),
        Meeting(
            meeting_key=1280,
            meeting_name="Chinese Grand Prix",
            circuit_key=49,
            circuit_short_name="Shanghai",
            country_name="China",
            date_start="2026-03-15T07:00:00+00:00",
        ),
        Meeting(
            meeting_key=1282,
            meeting_name="Bahrain Grand Prix",
            circuit_key=63,
            circuit_short_name="Sakhir",
            country_name="Bahrain",
            is_cancelled=True,
        ),
        Meeting(
            meeting_key=1302,
            meeting_name="Abu Dhabi Grand Prix",
            circuit_key=70,
            circuit_short_name="Yas Marina",
            country_name="UAE",
            date_start="2026-12-06T13:00:00+00:00",
        ),
    ]
    sessions = [
        Session(
            session_key=11201,
            meeting_key=1279,
            session_name="Race",
            session_type="Race",
            date_start="2026-03-08T04:00:00+00:00",
        ),
        Session(
            session_key=11240,
            meeting_key=1280,
            session_name="Sprint",
            session_type="Race",
            date_start="2026-03-14T03:00:00+00:00",
        ),
        Session(
            session_key=11245,
            meeting_key=1280,
            session_name="Race",
            session_type="Race",
            date_start="2026-03-15T07:00:00+00:00",
        ),
        Session(
            session_key=11260,
            meeting_key=1282,
            session_name="Race",
            session_type="Race",
            is_cancelled=True,
        ),
        Session(
            session_key=11436,
            meeting_key=1302,
            session_name="Race",
            session_type="Race",
            date_start="2026-12-06T13:00:00+00:00",
        ),
    ]
    results = [
        SessionResult(
            meeting_key=1279,
            session_key=11201,
            driver_number=1,
            position=1,
            points=25.0,
        ),
        SessionResult(
            meeting_key=1279,
            session_key=11201,
            driver_number=12,
            position=2,
            points=18.0,
        ),
        SessionResult(
            meeting_key=1280,
            session_key=11240,
            driver_number=12,
            position=1,
            points=8.0,
        ),
        SessionResult(
            meeting_key=1280,
            session_key=11245,
            driver_number=12,
            position=1,
            points=25.0,
        ),
    ]
    drivers = [
        Driver(
            driver_number=1,
            full_name="Lando NORRIS",
            name_acronym="NOR",
            team_name="McLaren",
            team_colour="F47600",
            session_key=11201,
        ),
        Driver(
            driver_number=12,
            full_name="Kimi ANTONELLI",
            name_acronym="ANT",
            team_name="Mercedes",
            team_colour="27F4D2",
            session_key=11245,
        ),
    ]
    return meetings, sessions, results, drivers


def test_build_season_summary_metrics_and_winners() -> None:
    """Valida contagem de corridas realizadas/previstas, sprints, vencedores e líder."""
    meetings, sessions, results, drivers = _season_fixtures()
    lookup = build_driver_lookup(drivers)
    session_lookup = build_session_driver_lookup(drivers)

    champ = [
        ChampionshipDriver(
            meeting_key=1280,
            session_key=11245,
            driver_number=12,
            position_current=1,
            points_current=51.0,
        ),
        ChampionshipDriver(
            meeting_key=1280,
            session_key=11245,
            driver_number=1,
            position_current=2,
            points_current=43.0,
        ),
    ]

    summary = build_season_summary(
        year=2026,
        meetings=meetings,
        sessions=sessions,
        season_results=results,
        championship_drivers=champ,
        driver_lookup=lookup,
        session_driver_lookup=session_lookup,
    )

    assert summary.races_completed == 2
    assert summary.races_scheduled == 3
    assert summary.sprint_races_completed == 1
    assert summary.sprint_races_scheduled == 1
    assert summary.different_winners == 2
    assert summary.leader_points == 51.0
    assert summary.leader_name == "Kimi ANTONELLI"
    assert summary.leader_flag == "🇮🇹"

    assert len(summary.gp_winners) == 2
    assert summary.gp_winners[0].gp_name == "Australian Grand Prix"
    assert summary.gp_winners[0].date_display == "08/03/2026"
    assert summary.gp_winners[0].winner.nationality_display == "🇬🇧 Reino Unido"
    assert summary.gp_winners[1].gp_name == "Chinese Grand Prix"
    assert summary.gp_winners[1].winner.full_name == "Kimi ANTONELLI"


def test_build_season_summary_fallback_without_championship_endpoint() -> None:
    """Calcula pontuação agregada via session_result se championship vier vazio."""
    meetings, sessions, results, drivers = _season_fixtures()
    lookup = build_driver_lookup(drivers)

    summary = build_season_summary(
        year=2026,
        meetings=meetings,
        sessions=sessions,
        season_results=results,
        championship_drivers=[],
        driver_lookup=lookup,
    )

    assert len(summary.driver_standings) == 2
    assert summary.driver_standings[0].driver.full_name == "Kimi ANTONELLI"
    assert summary.driver_standings[0].points == 51.0
    assert summary.leader_points == 51.0
