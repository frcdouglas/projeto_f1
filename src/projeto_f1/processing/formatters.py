"""Utilitários de formatação de tempos, velocidades, datas e deltas de F1."""

from datetime import datetime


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


def format_race_duration(duration_seconds: float | None) -> str:
    """Converte duração total de corrida em segundos para H:MM:SS.mmm ou M:SS.mmm."""
    if duration_seconds is None or duration_seconds <= 0:
        return "--"

    total_seconds = float(duration_seconds)
    hours = int(total_seconds // 3600)
    remainder = total_seconds % 3600
    minutes = int(remainder // 60)
    seconds = remainder % 60
    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:06.3f}"
    return f"{minutes}:{seconds:06.3f}"


def format_gap(gap_seconds: float) -> str:
    """Formata a diferença de tempo em relação à volta de referência (P1).

    Exemplos:
        0.0 -> "LÍDER"
        0.125 -> "+0.125s"
    """
    if gap_seconds <= 0.0005:
        return "LÍDER"
    return f"+{gap_seconds:.3f}s"


def format_race_status(dnf: bool = False, dns: bool = False, dsq: bool = False) -> str:
    """Retorna o status textual padronizado de conclusão da corrida."""
    if dsq:
        return "DSQ"
    if dns:
        return "DNS"
    if dnf:
        return "DNF"
    return "Finalizou"


def format_race_gap(
    position: int | None,
    duration: float | list[float | None] | None,
    gap_to_leader: float | str | list[float | str | None] | None,
    dnf: bool = False,
    dns: bool = False,
    dsq: bool = False,
) -> str:
    """Formata o tempo total do vencedor ou a diferença para o líder na corrida."""
    if dsq:
        return "DSQ"
    if dns:
        return "DNS"
    if dnf:
        return "DNF"

    if position == 1:
        if isinstance(duration, int | float) and duration > 0:
            return format_race_duration(float(duration))
        return "Vencedor"

    if isinstance(gap_to_leader, str) and gap_to_leader.strip():
        return gap_to_leader.strip()

    if isinstance(gap_to_leader, int | float):
        if gap_to_leader <= 0.0005:
            return "0.000s"
        return f"+{gap_to_leader:.3f}s"

    return "--"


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


def format_pit_duration(seconds: float | None) -> str:
    """Formata a duração de um pit stop em segundos com duas casas decimais."""
    if seconds is None or seconds <= 0:
        return "--"
    return f"{seconds:.2f}s"


def format_positions_gained(gained: int | None) -> str:
    """Formata o saldo de posições ganhas/perdidas em relação ao grid de largada."""
    if gained is None:
        return "--"
    if gained > 0:
        return f"+{gained}"
    return str(gained)


def format_points(points: float | None) -> str:
    """Formata pontuação removendo '.0' de valores inteiros."""
    if points is None:
        return "0"
    if float(points).is_integer():
        return str(int(points))
    return f"{points:.1f}"


def format_date_br(dt_value: datetime | str | None) -> str:
    """Formata uma data ISO ou datetime para o padrão brasileiro DD/MM/AAAA."""
    if dt_value is None:
        return "--"
    if isinstance(dt_value, datetime):
        return dt_value.strftime("%d/%m/%Y")
    text = str(dt_value).strip()
    if not text:
        return "--"
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return parsed.strftime("%d/%m/%Y")
    except ValueError:
        return text[:10]
