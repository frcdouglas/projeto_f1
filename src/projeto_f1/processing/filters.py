"""Regras de filtragem e saneamento de voltas da Fórmula 1."""

from projeto_f1.domain.lap import Lap


def is_valid_lap(lap: Lap) -> bool:
    """Verifica se uma volta é válida para fins de classificação esportiva.

    Regras:
    1. Não pode ser volta de saída dos boxes (is_pit_out_lap == False).
    2. Duração da volta não pode ser nula.
    3. Duração da volta deve ser estritamente maior que zero.
    """
    if lap.is_pit_out_lap:
        return False
    if lap.lap_duration is None:
        return False
    if lap.lap_duration <= 0:
        return False
    return True


def filter_valid_laps(laps: list[Lap]) -> list[Lap]:
    """Filtra e retorna apenas voltas válidas de uma lista de voltas brutas."""
    return [lap for lap in laps if is_valid_lap(lap)]
