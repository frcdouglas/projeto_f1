"""Testes unitários para voltas mais rápidas da temporada (Página 3)."""

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.results import SessionResult
from projeto_f1.domain.session import Session
from projeto_f1.processing.fastest_laps import (
    CATEGORY_GP,
    CATEGORY_PRACTICE,
    CATEGORY_QUALIFYING,
    build_season_fastest_laps,
    classify_gp_session,
    extract_best_lap_from_laps,
    extract_best_lap_from_session_results,
    summarize_fastest_laps,
)
from projeto_f1.processing.race_summary import build_driver_lookup


def test_classify_gp_session_excludes_sprints_testing_and_cancelled() -> None:
    """Classifica apenas Race, Qualifying e Practice 1-3 de GPs não cancelados."""
    race = Session(
        session_key=1, meeting_key=10, session_name="Race", session_type="Race"
    )
    quali = Session(
        session_key=2,
        meeting_key=10,
        session_name="Qualifying",
        session_type="Qualifying",
    )
    fp1 = Session(
        session_key=3,
        meeting_key=10,
        session_name="Practice 1",
        session_type="Practice",
    )
    sprint = Session(
        session_key=4, meeting_key=10, session_name="Sprint", session_type="Race"
    )
    sprint_q = Session(
        session_key=5,
        meeting_key=10,
        session_name="Sprint Qualifying",
        session_type="Qualifying",
    )
    test_day = Session(
        session_key=6, meeting_key=10, session_name="Day 1", session_type="Practice"
    )
    cancelled = Session(
        session_key=7,
        meeting_key=10,
        session_name="Race",
        session_type="Race",
        is_cancelled=True,
    )

    assert classify_gp_session(race) == (CATEGORY_GP, "GP (Corrida)")
    assert classify_gp_session(quali) == (CATEGORY_QUALIFYING, "Classificação")
    assert classify_gp_session(fp1) == (CATEGORY_PRACTICE, "Treino Livre 1 (FP1)")
    assert classify_gp_session(sprint) is None
    assert classify_gp_session(sprint_q) is None
    assert classify_gp_session(test_day) is None
    assert classify_gp_session(cancelled) is None


def test_extract_best_lap_from_session_results_handles_q1_q2_q3_list() -> None:
    """Encontra a volta mais rápida global em Qualifying mesmo se Q2 for mais rápido."""
    results = [
        SessionResult(
            meeting_key=1299,
            session_key=11408,
            driver_number=1,
            position=1,
            duration=[90.939, 89.207, 87.470],
        ),
        SessionResult(
            meeting_key=1299,
            session_key=11408,
            driver_number=3,
            position=2,
            duration=[90.500, 86.990, 87.600],
        ),
    ]
    best = extract_best_lap_from_session_results(results)
    assert best == (3, 86.990)

    fp_results = [
        SessionResult(
            meeting_key=1299,
            session_key=11405,
            driver_number=12,
            position=1,
            duration=71.717,
        ),
        SessionResult(
            meeting_key=1299,
            session_key=11405,
            driver_number=63,
            position=2,
            duration=71.950,
        ),
    ]
    assert extract_best_lap_from_session_results(fp_results) == (12, 71.717)
    assert extract_best_lap_from_session_results([]) is None


def test_extract_best_lap_from_laps_ignores_pit_out_and_invalid() -> None:
    """Descarta voltas de pit out e tempos nulos/inválidos."""
    laps = [
        Lap(
            meeting_key=1301,
            session_key=11428,
            driver_number=1,
            lap_number=1,
            lap_duration=60.0,
            is_pit_out_lap=True,
        ),
        Lap(
            meeting_key=1301,
            session_key=11428,
            driver_number=3,
            lap_number=40,
            lap_duration=85.100,
            is_pit_out_lap=False,
        ),
        Lap(
            meeting_key=1301,
            session_key=11428,
            driver_number=12,
            lap_number=48,
            lap_duration=84.900,
            is_pit_out_lap=False,
        ),
    ]
    best = extract_best_lap_from_laps(laps)
    assert best is not None
    assert best.driver_number == 12
    assert best.lap_duration == 84.900
    assert extract_best_lap_from_laps([]) is None


def test_build_and_summarize_season_fastest_laps() -> None:
    """Testa filtragem por categoria (padrão GP e combinada) e desempate no resumo."""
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
    ]
    sessions = [
        Session(
            session_key=11200,
            meeting_key=1279,
            session_name="Practice 1",
            session_type="Practice",
        ),
        Session(
            session_key=11202,
            meeting_key=1279,
            session_name="Qualifying",
            session_type="Qualifying",
        ),
        Session(
            session_key=11201,
            meeting_key=1279,
            session_name="Race",
            session_type="Race",
        ),
        Session(
            session_key=11240,
            meeting_key=1280,
            session_name="Sprint",
            session_type="Race",
        ),
        Session(
            session_key=11245,
            meeting_key=1280,
            session_name="Race",
            session_type="Race",
        ),
    ]
    season_results = [
        SessionResult(
            meeting_key=1279,
            session_key=11200,
            driver_number=1,
            position=1,
            duration=78.500,
        ),
        SessionResult(
            meeting_key=1279,
            session_key=11202,
            driver_number=3,
            position=1,
            duration=[77.5, 76.9, 76.4],
        ),
    ]
    race_fastest_laps: dict[int, Lap | None] = {
        11201: Lap(
            meeting_key=1279,
            session_key=11201,
            driver_number=3,
            lap_number=50,
            lap_duration=79.123,
            is_pit_out_lap=False,
        ),
        11245: Lap(
            meeting_key=1280,
            session_key=11245,
            driver_number=1,
            lap_number=45,
            lap_duration=94.500,
            is_pit_out_lap=False,
        ),
    }
    drivers = [
        Driver(
            driver_number=1,
            full_name="Lando NORRIS",
            name_acronym="NOR",
            team_name="McLaren",
            team_colour="F47600",
        ),
        Driver(
            driver_number=3,
            full_name="Max VERSTAPPEN",
            name_acronym="VER",
            team_name="Red Bull Racing",
            team_colour="3671C6",
        ),
    ]
    lookup = build_driver_lookup(drivers)

    # Padrão: apenas GP (Corrida) — empate 1x1 entre Verstappen e Norris
    gp_only_rows = build_season_fastest_laps(
        meetings=meetings,
        sessions=sessions,
        season_results=season_results,
        race_fastest_laps_by_session=race_fastest_laps,
        driver_lookup=lookup,
        selected_categories=[CATEGORY_GP],
    )
    assert len(gp_only_rows) == 2
    assert all(r.session_category == CATEGORY_GP for r in gp_only_rows)

    gp_summary = summarize_fastest_laps(gp_only_rows)
    assert gp_summary.max_count == 1
    assert len(gp_summary.leaders) == 2
    assert gp_summary.absolute_fastest is not None
    assert gp_summary.absolute_fastest.formatted_time == "1:19.123"

    # Combinado: GP + Classificação + Treino Livre
    combined_rows = build_season_fastest_laps(
        meetings=meetings,
        sessions=sessions,
        season_results=season_results,
        race_fastest_laps_by_session=race_fastest_laps,
        driver_lookup=lookup,
        selected_categories=[CATEGORY_GP, CATEGORY_QUALIFYING, CATEGORY_PRACTICE],
    )
    assert len(combined_rows) == 4
    combined_summary = summarize_fastest_laps(combined_rows)
    assert combined_summary.max_count == 2
    assert combined_summary.absolute_fastest is not None
    assert combined_summary.absolute_fastest.formatted_time == "1:16.400"

    # Lista vazia
    empty_summary = summarize_fastest_laps([])
    assert empty_summary.max_count == 0
    assert empty_summary.leaders == []
