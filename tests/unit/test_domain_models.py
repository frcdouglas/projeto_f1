"""Testes unitários para validação dos modelos de domínio (Pydantic v2)."""

from typing import Any

import pytest
from pydantic import ValidationError

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import EnrichedLap, Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.session import Session


def test_meeting_model_valid(sample_meeting_payload: dict[str, Any]) -> None:
    """Verifica se o modelo Meeting valida corretamente um payload válido."""
    meeting = Meeting.model_validate(sample_meeting_payload)
    assert meeting.meeting_key == 1229
    assert meeting.circuit_short_name == "Interlagos"
    assert meeting.country_name == "Brazil"
    assert meeting.year == 2024


def test_meeting_model_minimal() -> None:
    """Verifica se Meeting aceita campos mínimos obrigatórios."""
    data = {
        "meeting_key": 100,
        "meeting_name": "Test GP",
        "circuit_key": 10,
        "circuit_short_name": "Test Track",
        "country_name": "Testland",
    }
    meeting = Meeting.model_validate(data)
    assert meeting.meeting_official_name is None
    assert meeting.circuit_type is None


def test_session_model_valid(sample_session_payload: dict[str, Any]) -> None:
    """Verifica se o modelo Session valida os dados corretamente."""
    session = Session.model_validate(sample_session_payload)
    assert session.session_key == 9636
    assert session.meeting_key == 1229
    assert session.session_type == "Qualifying"


def test_driver_model_team_colour_normalization() -> None:
    """Testa a normalização do código hexadecimal de cor da escuderia."""
    # Caso 1: Sem prefixo '#'
    driver1 = Driver(
        driver_number=1,
        full_name="Max Verstappen",
        name_acronym="VER",
        team_name="Red Bull",
        team_colour="3671C6",
    )
    assert driver1.team_colour == "#3671C6"

    # Caso 2: Já com '#'
    driver2 = Driver(
        driver_number=44,
        full_name="Lewis Hamilton",
        name_acronym="HAM",
        team_name="Mercedes",
        team_colour="#27F4D2",
    )
    assert driver2.team_colour == "#27F4D2"

    # Caso 3: Nulo ou vazio -> fallback
    driver3 = Driver(
        driver_number=0,
        full_name="Unknown Driver",
        name_acronym="UNK",
        team_name="None",
        team_colour=None,
    )
    assert driver3.team_colour == "#CCCCCC"


def test_driver_model_none_fields_fallback() -> None:
    """Testa se valores None em campos de texto do piloto recebem fallback."""
    driver = Driver.model_validate(
        {
            "driver_number": 99,
            "full_name": None,
            "name_acronym": None,
            "team_name": None,
        }
    )
    assert driver.full_name == "Piloto Desconhecido"
    assert driver.name_acronym == "UNK"
    assert driver.team_name == "Escuderia Desconhecida"


def test_lap_model_valid(sample_lap_payload: dict[str, Any]) -> None:
    """Testa a validação completa do modelo Lap."""
    lap = Lap.model_validate(sample_lap_payload)
    assert lap.lap_number == 12
    assert lap.lap_duration == 70.254
    assert lap.is_pit_out_lap is False
    assert lap.st_speed == 330


def test_lap_model_nullable_fields() -> None:
    """Testa se o modelo Lap aceita lap_duration e setores nulos."""
    lap = Lap(
        meeting_key=1,
        session_key=2,
        driver_number=3,
        lap_number=1,
        lap_duration=None,
        is_pit_out_lap=True,
    )
    assert lap.lap_duration is None
    assert lap.is_pit_out_lap is True
    assert lap.duration_sector_1 is None


def test_lap_model_segments_with_none() -> None:
    """Testa aceitação de mini-setores com valores None retornados pela API OpenF1."""
    data = {
        "meeting_key": 1229,
        "session_key": 9636,
        "driver_number": 1,
        "lap_number": 5,
        "segments_sector_1": [2048, 2048, None],
        "segments_sector_2": [2048, 2049, None, None],
        "segments_sector_3": None,
        "is_pit_out_lap": None,
    }
    lap = Lap.model_validate(data)
    assert lap.segments_sector_1 == [2048, 2048, None]
    assert lap.segments_sector_2 == [2048, 2049, None, None]
    assert lap.segments_sector_3 == []
    assert lap.is_pit_out_lap is False


def test_lap_model_missing_required_fields() -> None:
    """Testa erro de validação quando campos obrigatórios estão ausentes."""
    with pytest.raises(ValidationError):
        Lap.model_validate({"driver_number": 1})


def test_enriched_lap_model(sample_driver_payload: dict[str, Any]) -> None:
    """Testa a integridade do modelo composto EnrichedLap."""
    driver = Driver.model_validate(sample_driver_payload)
    enriched = EnrichedLap(
        position=1,
        driver_number=driver.driver_number,
        lap_number=15,
        lap_duration=70.123,
        formatted_time="1:10.123",
        gap_to_leader="LÍDER",
        s1_formatted="18.200s",
        s2_formatted="32.400s",
        s3_formatted="19.523s",
        st_speed=330,
        driver=driver,
    )
    assert enriched.position == 1
    assert enriched.driver.name_acronym == "VER"
    assert enriched.formatted_time == "1:10.123"
