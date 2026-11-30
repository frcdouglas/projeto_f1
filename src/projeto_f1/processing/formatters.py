"""Utilitários de formatação de tempos e velocidades de Fórmula 1."""


def format_lap_time(duration_seconds: float | None) -> str:
    """Converte tempo em segundos para a notação de cronômetro oficial M:SS.mmm.

    Exemplos:
        72.584 -> "1:12.584"
        65.050 -> "1:05.050"
        58.200 -> "0:58.200"
    """
    if duration_seconds is None or duration_seconds <= 0:
        return "--:--.---"

    minutes = int(duration_seconds // 60)
    remaining_seconds = duration_seconds % 60
    return f"{minutes}:{remaining_seconds:06.3f}"


def format_gap(gap_seconds: float) -> str:
    """Formata a diferença de tempo em relação à volta de referência (P1).

    Exemplos:
        0.0 -> "LÍDER"
        0.125 -> "+0.125s"
    """
    if gap_seconds <= 0.0005:
        return "LÍDER"
    return f"+{gap_seconds:.3f}s"


def format_sector_time(duration_seconds: float | None) -> str:
    """Formata a duração de um setor em segundos com precisão de 3 casas decimais."""
    if duration_seconds is None or duration_seconds <= 0:
        return "--"
    return f"{duration_seconds:.3f}s"


def format_speed(speed: float | int | None) -> str:
    """Formata velocidade em km/h."""
    if speed is None or speed <= 0:
        return "--"
    return f"{int(round(speed))} km/h"
