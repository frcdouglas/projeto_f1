"""Testes unitários para modelos de resultados, pit stops, grid e campeonato."""

from projeto_f1.domain.analytics import DriverIdentity
from projeto_f1.domain.results import (
    ChampionshipDriver,
    PitStop,
    SessionResult,
    StartingGridEntry,
)


def test_session_result_normalization() -> None:
    """Valida normalização de campos nulos e tipos heterogêneos de SessionResult."""
    finisher = SessionResult(
        meeting_key=1301,
        session_key=11428,
        driver_number=12,
        position=1,
        number_of_laps=57,
        points=25.0,
        dnf=False,
        dns=False,
        dsq=False,
        duration=5038.209,
        gap_to_leader=0,
    )
    assert finisher.position == 1
    assert finisher.points == 25.0

    lapped_or_dnf = SessionResult(
        meeting_key=1301,
        session_key=11428,
        driver_number=41,
        position="RT",  # type: ignore[arg-type]
        points=None,  # type: ignore[arg-type]
        dnf=None,  # type: ignore[arg-type]
        gap_to_leader="+1 LAP",
    )
    assert lapped_or_dnf.position is None
    assert lapped_or_dnf.points == 0.0
    assert lapped_or_dnf.dnf is False
    assert lapped_or_dnf.gap_to_leader == "+1 LAP"


def test_starting_grid_and_pit_stop_models() -> None:
    """Valida StartingGridEntry e PitStop com stop_duration e lane_duration."""
    grid = StartingGridEntry(
        meeting_key=1301,
        session_key=11424,
        driver_number=63,
        position=1,
        lap_duration=81.695,
    )
    assert grid.position == 1
    assert grid.lap_duration == 81.695

    pit = PitStop(
        meeting_key=1301,
        session_key=11428,
        driver_number=12,
        lap_number=24,
        stop_duration=2.14,
        lane_duration=24.8,
        pit_duration=24.8,
    )
    assert pit.stop_duration == 2.14
    assert pit.lap_number == 24


def test_championship_driver_and_driver_identity_properties() -> None:
    """Valida normalização de ChampionshipDriver e rótulos de DriverIdentity."""
    champ = ChampionshipDriver(
        meeting_key=1301,
        session_key=11428,
        driver_number=12,
        position_start=1,
        position_current=1,
        points_start=None,  # type: ignore[arg-type]
        points_current=427.0,
    )
    assert champ.points_start == 0.0
    assert champ.points_current == 427.0

    identity = DriverIdentity(
        driver_number=5,
        full_name="Gabriel BORTOLETO",
        name_acronym="BOR",
        team_name="Audi",
        team_colour="#C0C0C0",
        country_code="BRA",
        nationality_flag="🇧🇷",
        nationality_name="Brasil",
    )
    assert identity.nationality_display == "🇧🇷 Brasil"
    assert identity.short_label_with_flag == "🇧🇷 BOR"
