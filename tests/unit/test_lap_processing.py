"""Testes unitários para regras de filtragem, saneamento e cálculo de ranking."""

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import Lap
from projeto_f1.processing.filters import filter_valid_laps, is_valid_lap
from projeto_f1.processing.ranking import calculate_top_laps


def test_is_valid_lap_pit_out() -> None:
    """Volta de saída do pit lane deve ser considerada inválida."""
    lap = Lap(
        meeting_key=1,
        session_key=1,
        driver_number=1,
        lap_number=1,
        lap_duration=80.0,
        is_pit_out_lap=True,
    )
    assert is_valid_lap(lap) is False


def test_is_valid_lap_none_duration() -> None:
    """Volta sem duração registrada (deletada ou incompleta) deve ser inválida."""
    lap = Lap(
        meeting_key=1,
        session_key=1,
        driver_number=1,
        lap_number=1,
        lap_duration=None,
        is_pit_out_lap=False,
    )
    assert is_valid_lap(lap) is False


def test_is_valid_lap_zero_or_negative_duration() -> None:
    """Volta com duração menor ou igual a zero deve ser inválida."""
    lap_zero = Lap(
        meeting_key=1,
        session_key=1,
        driver_number=1,
        lap_number=1,
        lap_duration=0.0,
        is_pit_out_lap=False,
    )
    lap_neg = Lap(
        meeting_key=1,
        session_key=1,
        driver_number=1,
        lap_number=1,
        lap_duration=-10.5,
        is_pit_out_lap=False,
    )
    assert is_valid_lap(lap_zero) is False
    assert is_valid_lap(lap_neg) is False


def test_is_valid_lap_success() -> None:
    """Volta válida regular deve ser aceita."""
    lap = Lap(
        meeting_key=1,
        session_key=1,
        driver_number=1,
        lap_number=5,
        lap_duration=71.200,
        is_pit_out_lap=False,
    )
    assert is_valid_lap(lap) is True


def test_filter_valid_laps(sample_laps_list: list[Lap]) -> None:
    """Testa se a lista filtrada exclui voltas out-lap e nulas."""
    valid = filter_valid_laps(sample_laps_list)
    # Na fixture: 9 voltas totais, 1 out-lap, 1 None duration -> 7 válidas
    assert len(valid) == 7
    assert all(not lap.is_pit_out_lap for lap in valid)
    assert all(lap.lap_duration is not None and lap.lap_duration > 0 for lap in valid)


def test_calculate_top_laps_limit_and_order(
    sample_laps_list: list[Lap], sample_drivers_list: list[Driver]
) -> None:
    """Testa se o ranking retorna rigorosamente o Top 5 ordenado pelo menor tempo."""
    top_5 = calculate_top_laps(
        laps=sample_laps_list,
        drivers=sample_drivers_list,
        limit=5,
        deduplicate_by_driver=True,
    )

    assert len(top_5) == 5

    # P1 esperado: Norris (driver 4) com 70.100s
    assert top_5[0].position == 1
    assert top_5[0].driver_number == 4
    assert top_5[0].driver.name_acronym == "NOR"
    assert top_5[0].lap_duration == 70.100
    assert top_5[0].gap_to_leader == "LÍDER"

    # P2 esperado: Verstappen (driver 1) com 70.250s (gap +0.150s)
    assert top_5[1].position == 2
    assert top_5[1].driver_number == 1
    assert top_5[1].driver.name_acronym == "VER"
    assert top_5[1].gap_to_leader == "+0.150s"

    # P3: Russell (driver 63) com 70.300s
    assert top_5[2].position == 3
    assert top_5[2].driver_number == 63

    # P4: Leclerc (driver 16) com 70.400s
    assert top_5[3].position == 4
    assert top_5[3].driver_number == 16

    # P5: Hamilton (driver 44) com 70.550s
    assert top_5[4].position == 5
    assert top_5[4].driver_number == 44

    # Sainz (70.700s) deve ter ficado de fora (era o 6º)


def test_calculate_top_laps_deduplication(
    sample_laps_list: list[Lap], sample_drivers_list: list[Driver]
) -> None:
    """Verifica se Norris teve apenas sua melhor volta (70.100) computada."""
    top_5 = calculate_top_laps(
        laps=sample_laps_list,
        drivers=sample_drivers_list,
        limit=5,
        deduplicate_by_driver=True,
    )
    norris_laps = [item for item in top_5 if item.driver_number == 4]
    assert len(norris_laps) == 1
    assert norris_laps[0].lap_duration == 70.100


def test_calculate_top_laps_empty() -> None:
    """Testa comportamento quando a lista de voltas é vazia."""
    assert calculate_top_laps([], []) == []


def test_calculate_top_laps_missing_driver_fallback(
    sample_laps_list: list[Lap],
) -> None:
    """Testa se pilotos não cadastrados na lista de drivers recebem fallback seguro."""
    # Passamos lista vazia de drivers
    top_laps = calculate_top_laps(sample_laps_list, drivers=[], limit=2)
    assert len(top_laps) == 2
    assert "Piloto #" in top_laps[0].driver.full_name
    assert top_laps[0].driver.team_colour == "#CCCCCC"
