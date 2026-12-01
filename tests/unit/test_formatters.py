"""Testes unitários para utilitários de formatação de tempos e telemetria."""

from datetime import datetime

from projeto_f1.processing.formatters import (
    format_date_br,
    format_gap,
    format_lap_time,
    format_pit_duration,
    format_points,
    format_positions_gained,
    format_race_duration,
    format_race_gap,
    format_race_status,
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


def test_format_race_duration() -> None:
    """Testa formatação de tempo total de corrida acima e abaixo de 1 hora."""
    assert format_race_duration(5038.209) == "1:23:58.209"
    assert format_race_duration(2535.123) == "42:15.123"
    assert format_race_duration(None) == "--"
    assert format_race_duration(0) == "--"


def test_format_race_status_and_gap() -> None:
    """Testa status de conclusão e formatação de tempo/diferença da corrida."""
    assert format_race_status() == "Finalizou"
    assert format_race_status(dnf=True) == "DNF"
    assert format_race_status(dns=True) == "DNS"
    assert format_race_status(dsq=True) == "DSQ"

    assert format_race_gap(1, 5038.209, 0) == "1:23:58.209"
    assert format_race_gap(1, None, 0) == "Vencedor"
    assert format_race_gap(2, 5069.685, 31.476) == "+31.476s"
    assert format_race_gap(2, 5069.685, 0.0) == "0.000s"
    assert format_race_gap(9, None, "+1 LAP") == "+1 LAP"
    assert format_race_gap(None, None, None, dnf=True) == "DNF"
    assert format_race_gap(None, None, None, dns=True) == "DNS"
    assert format_race_gap(None, None, None, dsq=True) == "DSQ"
    assert format_race_gap(15, None, None) == "--"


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


def test_format_pit_positions_points_and_date() -> None:
    """Testa formatadores auxiliares de pit stop, ganho de posições, pontos e data."""
    assert format_pit_duration(2.143) == "2.14s"
    assert format_pit_duration(None) == "--"

    assert format_positions_gained(5) == "+5"
    assert format_positions_gained(-3) == "-3"
    assert format_positions_gained(0) == "0"
    assert format_positions_gained(None) == "--"

    assert format_points(25.0) == "25"
    assert format_points(12.5) == "12.5"
    assert format_points(None) == "0"

    assert format_date_br("2026-11-29T16:00:00+00:00") == "29/11/2026"
    assert format_date_br(datetime(2026, 3, 8, 5, 0)) == "08/03/2026"
    assert format_date_br("2026-invalid") == "2026-inval"
    assert format_date_br("") == "--"
    assert format_date_br(None) == "--"
