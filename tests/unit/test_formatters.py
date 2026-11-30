"""Testes unitários para utilitários de formatação de tempos e telemetria."""

from projeto_f1.processing.formatters import (
    format_gap,
    format_lap_time,
    format_sector_time,
    format_speed,
)


def test_format_lap_time_standard() -> None:
    """Testa formatação de tempo padrão de volta."""
    assert format_lap_time(72.584) == "1:12.584"
    assert format_lap_time(65.050) == "1:05.050"


def test_format_lap_time_sub_minute() -> None:
    """Testa formatação de tempos abaixo de 1 minuto."""
    assert format_lap_time(58.200) == "0:58.200"
    assert format_lap_time(9.5) == "0:09.500"


def test_format_lap_time_multi_minute() -> None:
    """Testa circuitos longos como Spa-Francorchamps (> 1m40s) ou voltas lentas."""
    assert format_lap_time(105.123) == "1:45.123"
    assert format_lap_time(125.000) == "2:05.000"


def test_format_lap_time_invalid() -> None:
    """Testa entradas nulas, zero ou negativas."""
    assert format_lap_time(None) == "--:--.---"
    assert format_lap_time(0.0) == "--:--.---"
    assert format_lap_time(-15.2) == "--:--.---"


def test_format_gap() -> None:
    """Testa cálculo e exibição do gap em relação ao líder."""
    assert format_gap(0.0) == "LÍDER"
    assert format_gap(0.0002) == "LÍDER"
    assert format_gap(0.125) == "+0.125s"
    assert format_gap(1.500) == "+1.500s"


def test_format_sector_time() -> None:
    """Testa formatação de tempo de setor."""
    assert format_sector_time(18.234) == "18.234s"
    assert format_sector_time(None) == "--"
    assert format_sector_time(0.0) == "--"


def test_format_speed() -> None:
    """Testa formatação de velocidades aferidas."""
    assert format_speed(330.2) == "330 km/h"
    assert format_speed(315) == "315 km/h"
    assert format_speed(None) == "--"
    assert format_speed(0) == "--"
