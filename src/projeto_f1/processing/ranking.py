"""Cálculo do ranking das voltas mais rápidas e enriquecimento com pilotos."""

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import EnrichedLap, Lap
from projeto_f1.processing.filters import filter_valid_laps
from projeto_f1.processing.formatters import (
    format_gap,
    format_lap_time,
    format_sector_time,
)


def calculate_top_laps(
    laps: list[Lap],
    drivers: list[Driver],
    limit: int = 5,
    deduplicate_by_driver: bool = True,
) -> list[EnrichedLap]:
    """Calcula o ranking das melhores voltas enriquecidas com os pilotos.

    Args:
        laps: Lista de voltas brutas da sessão.
        drivers: Lista de pilotos da sessão para correlação de dados.
        limit: Quantidade de posições do ranking (padrão: 5).
        deduplicate_by_driver: Se True, preserva apenas a melhor volta de cada piloto.

    Returns:
        Lista de EnrichedLap ordenada de forma ascendente pela duração da volta.
    """
    valid_laps = filter_valid_laps(laps)
    if not valid_laps:
        return []

    if deduplicate_by_driver:
        best_per_driver: dict[int, Lap] = {}
        for lap in valid_laps:
            driver_num = lap.driver_number
            if driver_num not in best_per_driver or (
                lap.lap_duration
                and best_per_driver[driver_num].lap_duration
                and lap.lap_duration < best_per_driver[driver_num].lap_duration  # type: ignore
            ):
                best_per_driver[driver_num] = lap
        ranked_laps = sorted(
            best_per_driver.values(),
            key=lambda item: item.lap_duration
            if item.lap_duration is not None
            else float("inf"),
        )
    else:
        ranked_laps = sorted(
            valid_laps,
            key=lambda item: item.lap_duration
            if item.lap_duration is not None
            else float("inf"),
        )

    top_laps = ranked_laps[:limit]
    if not top_laps:
        return []

    driver_map: dict[int, Driver] = {d.driver_number: d for d in drivers}
    leader_time = top_laps[0].lap_duration or 0.0

    results: list[EnrichedLap] = []
    for idx, lap in enumerate(top_laps, start=1):
        lap_time = lap.lap_duration or 0.0
        gap_sec = max(0.0, lap_time - leader_time)

        driver = driver_map.get(
            lap.driver_number,
            Driver(
                driver_number=lap.driver_number,
                full_name=f"Piloto #{lap.driver_number}",
                name_acronym=f"P{lap.driver_number}",
                team_name="Escuderia Desconhecida",
                team_colour="#CCCCCC",
            ),
        )

        enriched = EnrichedLap(
            position=idx,
            driver_number=lap.driver_number,
            lap_number=lap.lap_number,
            lap_duration=lap_time,
            formatted_time=format_lap_time(lap_time),
            gap_to_leader=format_gap(gap_sec),
            duration_sector_1=lap.duration_sector_1,
            duration_sector_2=lap.duration_sector_2,
            duration_sector_3=lap.duration_sector_3,
            s1_formatted=format_sector_time(lap.duration_sector_1),
            s2_formatted=format_sector_time(lap.duration_sector_2),
            s3_formatted=format_sector_time(lap.duration_sector_3),
            st_speed=lap.st_speed,
            driver=driver,
        )
        results.append(enriched)

    return results
