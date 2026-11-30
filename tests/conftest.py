"""Fixtures e mocks compartilhados para os testes unitários."""

from typing import Any

import pytest

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import Lap


@pytest.fixture
def sample_meeting_payload() -> dict[str, Any]:
    """Payload de exemplo retornado pelo endpoint /v1/meetings."""
    return {
        "meeting_key": 1229,
        "meeting_name": "São Paulo Grand Prix",
        "meeting_official_name": "FORMULA 1 ROLEX GRANDE PRÊMIO DE SÃO PAULO 2024",
        "circuit_key": 14,
        "circuit_short_name": "Interlagos",
        "circuit_type": "Permanent",
        "country_key": 32,
        "country_code": "BRA",
        "country_name": "Brazil",
        "date_start": "2024-11-01T14:30:00+00:00",
        "date_end": "2024-11-03T19:00:00+00:00",
        "gmt_offset": "-03:00",
        "year": 2024,
    }


@pytest.fixture
def sample_session_payload() -> dict[str, Any]:
    """Payload de exemplo retornado pelo endpoint /v1/sessions."""
    return {
        "session_key": 9636,
        "meeting_key": 1229,
        "session_name": "Qualifying",
        "session_type": "Qualifying",
        "date_start": "2024-11-02T18:00:00+00:00",
        "date_end": "2024-11-02T19:00:00+00:00",
        "gmt_offset": "-03:00",
        "circuit_key": 14,
        "circuit_short_name": "Interlagos",
        "country_name": "Brazil",
        "year": 2024,
    }


@pytest.fixture
def sample_driver_payload() -> dict[str, Any]:
    """Payload de exemplo retornado pelo endpoint /v1/drivers."""
    return {
        "driver_number": 1,
        "broadcast_name": "M VERSTAPPEN",
        "full_name": "Max Verstappen",
        "name_acronym": "VER",
        "team_name": "Red Bull Racing",
        "team_colour": "3671C6",
        "first_name": "Max",
        "last_name": "Verstappen",
        "headshot_url": "https://media.formula1.com/d_driver_fallback_image.png",
        "country_code": "NED",
        "session_key": 9636,
        "meeting_key": 1229,
    }


@pytest.fixture
def sample_lap_payload() -> dict[str, Any]:
    """Payload de exemplo retornado pelo endpoint /v1/laps."""
    return {
        "meeting_key": 1229,
        "session_key": 9636,
        "driver_number": 1,
        "lap_number": 12,
        "lap_duration": 70.254,
        "duration_sector_1": 18.234,
        "duration_sector_2": 32.510,
        "duration_sector_3": 19.510,
        "is_pit_out_lap": False,
        "i1_speed": 312,
        "i2_speed": 298,
        "st_speed": 330,
        "date_start": "2024-11-02T18:25:00+00:00",
    }


@pytest.fixture
def sample_drivers_list() -> list[Driver]:
    """Lista de pilotos para testes de ranking e relacionamento."""
    return [
        Driver(
            driver_number=1,
            full_name="Max Verstappen",
            name_acronym="VER",
            team_name="Red Bull Racing",
            team_colour="3671C6",
        ),
        Driver(
            driver_number=4,
            full_name="Lando Norris",
            name_acronym="NOR",
            team_name="McLaren",
            team_colour="FF8000",
        ),
        Driver(
            driver_number=16,
            full_name="Charles Leclerc",
            name_acronym="LEC",
            team_name="Ferrari",
            team_colour="E80020",
        ),
        Driver(
            driver_number=44,
            full_name="Lewis Hamilton",
            name_acronym="HAM",
            team_name="Mercedes",
            team_colour="27F4D2",
        ),
        Driver(
            driver_number=63,
            full_name="George Russell",
            name_acronym="RUS",
            team_name="Mercedes",
            team_colour="27F4D2",
        ),
        Driver(
            driver_number=55,
            full_name="Carlos Sainz",
            name_acronym="SAI",
            team_name="Ferrari",
            team_colour="E80020",
        ),
    ]


@pytest.fixture
def sample_laps_list() -> list[Lap]:
    """Lista de voltas para testar filtros, descarte de out-laps e tempos nulos."""
    return [
        # Out-lap de Verstappen (deve ser descartada)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=1,
            lap_number=1,
            lap_duration=95.000,
            is_pit_out_lap=True,
        ),
        # Volta cancelada de Norris por track limits (deve ser descartada)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=4,
            lap_number=2,
            lap_duration=None,
            is_pit_out_lap=False,
        ),
        # Volta válida P1: Norris (70.100s)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=4,
            lap_number=10,
            lap_duration=70.100,
            duration_sector_1=18.100,
            duration_sector_2=32.400,
            duration_sector_3=19.600,
            st_speed=332,
            is_pit_out_lap=False,
        ),
        # Volta válida P2: Verstappen (70.250s)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=1,
            lap_number=15,
            lap_duration=70.250,
            duration_sector_1=18.200,
            duration_sector_2=32.500,
            duration_sector_3=19.550,
            st_speed=330,
            is_pit_out_lap=False,
        ),
        # Volta mais lenta de Norris (70.800s - deve ser desduplicada se ativado)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=4,
            lap_number=8,
            lap_duration=70.800,
            is_pit_out_lap=False,
        ),
        # Volta válida P3: Russell (70.300s)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=63,
            lap_number=12,
            lap_duration=70.300,
            duration_sector_1=18.250,
            duration_sector_2=32.550,
            duration_sector_3=19.500,
            st_speed=329,
            is_pit_out_lap=False,
        ),
        # Volta válida P4: Leclerc (70.400s)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=16,
            lap_number=14,
            lap_duration=70.400,
            duration_sector_1=18.300,
            duration_sector_2=32.600,
            duration_sector_3=19.500,
            st_speed=328,
            is_pit_out_lap=False,
        ),
        # Volta válida P5: Hamilton (70.550s)
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=44,
            lap_number=11,
            lap_duration=70.550,
            duration_sector_1=18.350,
            duration_sector_2=32.650,
            duration_sector_3=19.550,
            st_speed=327,
            is_pit_out_lap=False,
        ),
        # Volta válida P6: Sainz (70.700s) - deve ficar fora do Top 5
        Lap(
            meeting_key=1229,
            session_key=9636,
            driver_number=55,
            lap_number=9,
            lap_duration=70.700,
            duration_sector_1=18.400,
            duration_sector_2=32.700,
            duration_sector_3=19.600,
            st_speed=325,
            is_pit_out_lap=False,
        ),
    ]
