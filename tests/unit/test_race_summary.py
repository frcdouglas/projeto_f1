"""Testes unitários para o resumo da última corrida (Página 1)."""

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
from projeto_f1.processing.race_summary import (
    build_championship_standings,
    build_driver_lookup,
    build_race_classification,
    build_race_summary,
    build_session_driver_lookup,
    calculate_race_highlights,
    find_qualifying_session,
    get_completed_gp_races,
    is_grand_prix_meeting,
    select_latest_completed_race,
)


def _sample_drivers() -> list[Driver]:
    return [
        Driver(
            driver_number=12,
            full_name="Kimi ANTONELLI",
            name_acronym="ANT",
            team_name="Mercedes",
            team_colour="27F4D2",
            country_code=None,
            headshot_url="https://example.com/ant.png",
            session_key=11428,
        ),
        Driver(
            driver_number=63,
            full_name="George RUSSELL",
            name_acronym="RUS",
            team_name="Mercedes",
            team_colour="27F4D2",
            country_code=None,
            session_key=11428,
        ),
        Driver(
            driver_number=5,
            full_name="Gabriel BORTOLETO",
            name_acronym="BOR",
            team_name="Audi",
            team_colour="C0C0C0",
            country_code=None,
            session_key=11428,
        ),
        Driver(
            driver_number=14,
            full_name="Fernando ALONSO",
            name_acronym="ALO",
            team_name="Aston Martin",
            team_colour="229971",
            country_code="ESP",
            session_key=11428,
        ),
    ]


def test_is_grand_prix_meeting_filters_testing_and_cancelled() -> None:
    """Exclui testes de pré-temporada e eventos cancelados."""
    gp = Meeting(
        meeting_key=1301,
        meeting_name="Qatar Grand Prix",
        circuit_key=150,
        circuit_short_name="Lusail",
        country_name="Qatar",
        is_cancelled=False,
    )
    testing = Meeting(
        meeting_key=1304,
        meeting_name="Pre-Season Testing",
        circuit_key=63,
        circuit_short_name="Sakhir",
        country_name="Bahrain",
    )
    cancelled = Meeting(
        meeting_key=1282,
        meeting_name="Bahrain Grand Prix",
        circuit_key=63,
        circuit_short_name="Sakhir",
        country_name="Bahrain",
        is_cancelled=True,
    )
    assert is_grand_prix_meeting(gp) is True
    assert is_grand_prix_meeting(testing) is False
    assert is_grand_prix_meeting(cancelled) is False


def test_select_latest_completed_race_and_find_qualifying() -> None:
    """Seleciona a última corrida concluída ignorando corridas futuras sem resultado."""
    meetings = [
        Meeting(
            meeting_key=1301,
            meeting_name="Qatar Grand Prix",
            circuit_key=150,
            circuit_short_name="Lusail",
            country_name="Qatar",
            date_start="2026-11-27T13:30:00+00:00",
        ),
        Meeting(
            meeting_key=1302,
            meeting_name="Abu Dhabi Grand Prix",
            circuit_key=70,
            circuit_short_name="Yas Marina",
            country_name="UAE",
            date_start="2026-12-04T09:30:00+00:00",
        ),
    ]
    sessions = [
        Session(
            session_key=11424,
            meeting_key=1301,
            session_name="Qualifying",
            session_type="Qualifying",
            date_start="2026-11-28T16:00:00+00:00",
        ),
        Session(
            session_key=11428,
            meeting_key=1301,
            session_name="Race",
            session_type="Race",
            date_start="2026-11-29T16:00:00+00:00",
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
            meeting_key=1301,
            session_key=11428,
            driver_number=12,
            position=1,
            points=25.0,
        )
    ]

    completed = get_completed_gp_races(meetings, sessions, results)
    assert len(completed) == 1
    latest = select_latest_completed_race(meetings, sessions, results)
    assert latest is not None
    assert latest[0].meeting_name == "Qatar Grand Prix"
    assert latest[1].session_key == 11428

    quali = find_qualifying_session(sessions, 1301)
    assert quali is not None and quali.session_key == 11424
    assert find_qualifying_session(sessions, 1302) is None


def test_build_race_summary_podium_highlights_classification_and_top5() -> None:
    """Valida a construção completa do resumo da última corrida."""
    drivers = _sample_drivers()
    lookup = build_driver_lookup(drivers, preferred_session_key=11428)
    session_lookup = build_session_driver_lookup(drivers)

    meeting = Meeting(
        meeting_key=1301,
        meeting_name="Qatar Grand Prix",
        circuit_key=150,
        circuit_short_name="Lusail",
        country_name="Qatar",
        country_code="QAT",
        date_start="2026-11-29T16:00:00+00:00",
    )
    session = Session(
        session_key=11428,
        meeting_key=1301,
        session_name="Race",
        session_type="Race",
        date_start="2026-11-29T16:00:00+00:00",
    )
    results = [
        SessionResult(
            meeting_key=1301,
            session_key=11428,
            driver_number=12,
            position=1,
            number_of_laps=57,
            points=25.0,
            duration=5038.209,
            gap_to_leader=0,
        ),
        SessionResult(
            meeting_key=1301,
            session_key=11428,
            driver_number=63,
            position=2,
            number_of_laps=57,
            points=18.0,
            duration=5069.685,
            gap_to_leader=31.476,
        ),
        SessionResult(
            meeting_key=1301,
            session_key=11428,
            driver_number=5,
            position=3,
            number_of_laps=57,
            points=15.0,
            duration=5075.100,
            gap_to_leader=36.891,
        ),
        SessionResult(
            meeting_key=1301,
            session_key=11428,
            driver_number=14,
            position=None,
            number_of_laps=12,
            points=0.0,
            dnf=True,
        ),
    ]
    grid = [
        StartingGridEntry(
            meeting_key=1301, session_key=11424, driver_number=63, position=1
        ),
        StartingGridEntry(
            meeting_key=1301, session_key=11424, driver_number=12, position=3
        ),
        StartingGridEntry(
            meeting_key=1301, session_key=11424, driver_number=5, position=10
        ),
        StartingGridEntry(
            meeting_key=1301, session_key=11424, driver_number=14, position=8
        ),
    ]
    laps = [
        Lap(
            meeting_key=1301,
            session_key=11428,
            driver_number=12,
            lap_number=48,
            lap_duration=85.407,
            st_speed=340,
            is_pit_out_lap=False,
        ),
        Lap(
            meeting_key=1301,
            session_key=11428,
            driver_number=5,
            lap_number=32,
            lap_duration=86.100,
            st_speed=356,
            is_pit_out_lap=False,
        ),
        Lap(
            meeting_key=1301,
            session_key=11428,
            driver_number=63,
            lap_number=1,
            lap_duration=70.000,
            st_speed=300,
            is_pit_out_lap=True,
        ),
    ]
    pits = [
        PitStop(
            meeting_key=1301,
            session_key=11428,
            driver_number=63,
            lap_number=22,
            stop_duration=2.12,
            pit_duration=24.5,
        ),
        PitStop(
            meeting_key=1301,
            session_key=11428,
            driver_number=12,
            lap_number=25,
            stop_duration=2.45,
            pit_duration=24.9,
        ),
    ]
    champ = [
        ChampionshipDriver(
            meeting_key=1301,
            session_key=11428,
            driver_number=12,
            position_start=1,
            position_current=1,
            points_start=402.0,
            points_current=427.0,
        ),
        ChampionshipDriver(
            meeting_key=1301,
            session_key=11428,
            driver_number=63,
            position_start=2,
            position_current=2,
            points_start=380.0,
            points_current=398.0,
        ),
    ]

    summary = build_race_summary(
        meeting=meeting,
        session=session,
        results=results,
        starting_grid=grid,
        laps=laps,
        pit_stops=pits,
        championship_drivers=champ,
        driver_lookup=lookup,
        session_driver_lookup=session_lookup,
    )

    assert len(summary.podium) == 3
    assert summary.podium[0].driver.full_name == "Kimi ANTONELLI"
    assert summary.podium[0].driver.nationality_display == "🇮🇹 Itália"
    assert summary.podium[0].driver.nationality_flag_url == (
        "https://flagcdn.com/w40/it.png"
    )
    assert summary.podium[2].driver.nationality_display == "🇧🇷 Brasil"
    assert summary.podium[2].driver.nationality_flag_url == (
        "https://flagcdn.com/w40/br.png"
    )

    assert summary.highlights.fastest_lap is not None
    assert summary.highlights.fastest_lap.value == "1:25.407"
    assert summary.highlights.fastest_lap.driver_name == "Kimi ANTONELLI"

    assert summary.highlights.top_speed is not None
    assert summary.highlights.top_speed.value == "356 km/h"
    assert summary.highlights.top_speed.driver_name == "Gabriel BORTOLETO"

    assert summary.highlights.fastest_pit_stop is not None
    assert summary.highlights.fastest_pit_stop.value == "2.12s"
    assert summary.highlights.fastest_pit_stop.driver_name == "George RUSSELL"

    assert summary.highlights.biggest_gainer is not None
    assert summary.highlights.biggest_gainer.value == "+7 posições"
    assert summary.highlights.biggest_gainer.driver_name == "Gabriel BORTOLETO"

    assert len(summary.classification) == 4
    dnf_row = summary.classification[-1]
    assert dnf_row.status == "DNF"
    assert dnf_row.positions_gained is None
    assert dnf_row.positions_gained_display == "--"

    assert len(summary.championship_top5) == 2
    assert summary.championship_top5[0].points == 427.0


def test_highlights_fallbacks_for_2023_pit_and_intermediate_speed() -> None:
    """Garante fallback para pit_duration (quando stop_duration=None) e i1/i2_speed."""
    lookup = build_driver_lookup(_sample_drivers())
    laps = [
        Lap(
            meeting_key=1226,
            session_key=9197,
            driver_number=14,
            lap_number=10,
            lap_duration=88.5,
            i1_speed=312,
            st_speed=None,
            is_pit_out_lap=False,
        )
    ]
    pits = [
        PitStop(
            meeting_key=1226,
            session_key=9197,
            driver_number=14,
            lap_number=18,
            stop_duration=None,
            pit_duration=22.7,
        )
    ]
    classification = build_race_classification([], [], lookup)
    highlights = calculate_race_highlights(classification, laps, pits, lookup)

    assert highlights.top_speed is not None
    assert highlights.top_speed.value == "312 km/h"
    assert "Intermediário" in highlights.top_speed.detail

    assert highlights.fastest_pit_stop is not None
    assert highlights.fastest_pit_stop.value == "22.70s"
    assert "Pit lane" in highlights.fastest_pit_stop.detail
    assert highlights.biggest_gainer is None


def test_championship_standings_limit_top5() -> None:
    """Confirma que build_championship_standings respeita ordenação e limite Top 5."""
    lookup = build_driver_lookup(_sample_drivers())
    entries = [
        ChampionshipDriver(
            meeting_key=1301,
            session_key=11428,
            driver_number=i,
            position_start=i,
            position_current=i,
            points_start=float(100 - i * 10),
            points_current=float(120 - i * 10),
        )
        for i in range(1, 8)
    ]
    top5 = build_championship_standings(entries, lookup, limit=5)
    assert len(top5) == 5
    assert [row.position for row in top5] == [1, 2, 3, 4, 5]
