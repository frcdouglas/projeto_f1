"""Processamento do resumo da última corrida, destaques, classificação e Top 5."""

from projeto_f1.domain.analytics import (
    ChampionshipStandingRow,
    DriverIdentity,
    RaceClassificationRow,
    RaceHighlight,
    RaceHighlights,
    RaceSummary,
)
from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.results import (
    ChampionshipDriver,
    PitStop,
    SessionResult,
    StartingGridEntry,
)
from projeto_f1.domain.session import Session
from projeto_f1.processing.filters import filter_valid_laps
from projeto_f1.processing.formatters import (
    format_lap_time,
    format_pit_duration,
    format_positions_gained,
    format_race_gap,
    format_race_status,
    format_speed,
)
from projeto_f1.utils.nationalities import (
    get_country_flag_url,
    resolve_driver_nationality,
)


def is_grand_prix_meeting(meeting: Meeting) -> bool:
    """Retorna True apenas para Grandes Prêmios oficiais não cancelados."""
    if meeting.is_cancelled:
        return False
    return "testing" not in meeting.meeting_name.lower()


def _to_driver_identity(
    driver: Driver, fallback_country_code: str | None = None
) -> DriverIdentity:
    """Converte um modelo Driver em DriverIdentity com nacionalidade e bandeira."""
    code, flag, country_name = resolve_driver_nationality(
        country_code=driver.country_code or fallback_country_code,
        full_name=driver.full_name,
        name_acronym=driver.name_acronym,
    )
    return DriverIdentity(
        driver_number=driver.driver_number,
        full_name=driver.full_name,
        name_acronym=driver.name_acronym,
        team_name=driver.team_name,
        team_colour=driver.team_colour,
        headshot_url=driver.headshot_url,
        country_code=code,
        nationality_flag=flag,
        nationality_flag_url=get_country_flag_url(code),
        nationality_name=country_name,
    )


def build_driver_lookup(
    drivers: list[Driver], preferred_session_key: int | None = None
) -> dict[int, DriverIdentity]:
    """Consolida o dicionário driver_number -> DriverIdentity priorizando a sessão alvo.

    Preserva metadados úteis (como foto ou country_code) caso o registro mais
    recente retorne valores nulos.
    """
    sorted_drivers = sorted(
        drivers,
        key=lambda d: (
            1
            if preferred_session_key is not None
            and d.session_key == preferred_session_key
            else 0,
            d.session_key or 0,
        ),
    )

    lookup: dict[int, DriverIdentity] = {}
    for driver in sorted_drivers:
        prev = lookup.get(driver.driver_number)
        identity = _to_driver_identity(
            driver,
            fallback_country_code=prev.country_code if prev else None,
        )
        if prev and not identity.headshot_url and prev.headshot_url:
            identity = identity.model_copy(update={"headshot_url": prev.headshot_url})
        lookup[driver.driver_number] = identity

    return lookup


def build_session_driver_lookup(
    drivers: list[Driver],
) -> dict[tuple[int, int], DriverIdentity]:
    """Mapeia (session_key, driver_number) -> DriverIdentity para precisão por GP."""
    by_session: dict[tuple[int, int], DriverIdentity] = {}
    for driver in drivers:
        if driver.session_key is not None:
            by_session[(driver.session_key, driver.driver_number)] = (
                _to_driver_identity(driver)
            )
    return by_session


def resolve_driver_identity(
    driver_number: int,
    driver_lookup: dict[int, DriverIdentity],
    session_key: int | None = None,
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> DriverIdentity:
    """Resolve a identidade de um piloto priorizando a sessão específica."""
    if session_key is not None and session_driver_lookup:
        exact = session_driver_lookup.get((session_key, driver_number))
        if exact is not None:
            return exact

    if driver_number in driver_lookup:
        return driver_lookup[driver_number]

    return DriverIdentity(
        driver_number=driver_number,
        full_name=f"Piloto #{driver_number}",
        name_acronym=f"P{driver_number}",
        team_name="Escuderia Desconhecida",
        team_colour="#CCCCCC",
    )


def get_completed_gp_races(
    meetings: list[Meeting],
    sessions: list[Session],
    season_results: list[SessionResult],
) -> list[tuple[Meeting, Session]]:
    """Retorna os pares (Meeting, Session) dos GPs realizados em ordem cronológica."""
    gp_meetings = {m.meeting_key: m for m in meetings if is_grand_prix_meeting(m)}
    completed_session_keys = {
        r.session_key for r in season_results if r.position is not None
    }

    races: list[tuple[Meeting, Session]] = []
    for session in sessions:
        if (
            session.is_cancelled
            or session.session_type != "Race"
            or session.session_name != "Race"
        ):
            continue
        meeting = gp_meetings.get(session.meeting_key)
        if meeting is None:
            continue
        if session.session_key in completed_session_keys:
            races.append((meeting, session))

    races.sort(
        key=lambda item: (
            str(item[1].date_start or item[0].date_start or ""),
            item[1].session_key,
        )
    )
    return races


def select_latest_completed_race(
    meetings: list[Meeting],
    sessions: list[Session],
    season_results: list[SessionResult],
) -> tuple[Meeting, Session] | None:
    """Seleciona o Grande Prêmio realizado mais recente da temporada."""
    completed = get_completed_gp_races(meetings, sessions, season_results)
    if not completed:
        return None
    return completed[-1]


def find_qualifying_session(
    sessions: list[Session], meeting_key: int
) -> Session | None:
    """Localiza a sessão oficial de Classificação do GP para buscar o starting_grid."""
    for session in sessions:
        if (
            session.meeting_key == meeting_key
            and not session.is_cancelled
            and session.session_type == "Qualifying"
            and session.session_name == "Qualifying"
        ):
            return session
    return None


def build_race_classification(
    results: list[SessionResult],
    starting_grid: list[StartingGridEntry],
    driver_lookup: dict[int, DriverIdentity],
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> list[RaceClassificationRow]:
    """Constrói a classificação completa da corrida com largada, ganho e status."""
    grid_by_driver: dict[int, int] = {
        entry.driver_number: entry.position for entry in starting_grid
    }

    sorted_results = sorted(
        results,
        key=lambda r: (
            0 if r.position is not None else 1,
            r.position if r.position is not None else 999,
            1 if r.dsq else 0,
            1 if r.dns else 0,
            -(r.number_of_laps or 0),
            r.driver_number,
        ),
    )

    rows: list[RaceClassificationRow] = []
    for result in sorted_results:
        driver = resolve_driver_identity(
            driver_number=result.driver_number,
            driver_lookup=driver_lookup,
            session_key=result.session_key,
            session_driver_lookup=session_driver_lookup,
        )
        status = format_race_status(dnf=result.dnf, dns=result.dns, dsq=result.dsq)
        grid_pos = grid_by_driver.get(result.driver_number)
        grid_display = f"P{grid_pos}" if grid_pos is not None else "--"

        positions_gained: int | None = None
        if (
            grid_pos is not None
            and result.position is not None
            and status == "Finalizou"
        ):
            positions_gained = grid_pos - result.position

        pos_display = f"{result.position}º" if result.position is not None else status

        rows.append(
            RaceClassificationRow(
                position=result.position,
                position_display=pos_display,
                driver=driver,
                grid_position=grid_pos,
                grid_display=grid_display,
                positions_gained=positions_gained,
                positions_gained_display=format_positions_gained(positions_gained),
                time_or_gap=format_race_gap(
                    position=result.position,
                    duration=result.duration,
                    gap_to_leader=result.gap_to_leader,
                    dnf=result.dnf,
                    dns=result.dns,
                    dsq=result.dsq,
                ),
                points=result.points,
                status=status,
            )
        )

    return rows


def _find_fastest_lap_highlight(
    laps: list[Lap],
    driver_lookup: dict[int, DriverIdentity],
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> RaceHighlight | None:
    valid_laps = filter_valid_laps(laps)
    if not valid_laps:
        return None
    best = min(
        valid_laps,
        key=lambda lap: (
            lap.lap_duration if lap.lap_duration is not None else float("inf"),
            lap.lap_number,
        ),
    )
    driver = resolve_driver_identity(
        best.driver_number, driver_lookup, best.session_key, session_driver_lookup
    )
    return RaceHighlight(
        title="Volta Mais Rápida",
        value=format_lap_time(best.lap_duration),
        driver_name=driver.full_name,
        driver_flag=driver.nationality_flag,
        driver_flag_url=driver.nationality_flag_url,
        team_name=driver.team_name,
        team_colour=driver.team_colour,
        detail=f"Volta {best.lap_number}",
    )


def _find_top_speed_highlight(
    laps: list[Lap],
    driver_lookup: dict[int, DriverIdentity],
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> RaceHighlight | None:
    best_speed = 0.0
    best_lap: Lap | None = None
    speed_source = "Speed Trap"

    for lap in laps:
        if lap.st_speed is not None and float(lap.st_speed) > best_speed:
            best_speed = float(lap.st_speed)
            best_lap = lap

    if best_lap is None:
        speed_source = "Intermediário"
        for lap in laps:
            for candidate in (lap.i1_speed, lap.i2_speed):
                if candidate is not None and float(candidate) > best_speed:
                    best_speed = float(candidate)
                    best_lap = lap

    if best_lap is None or best_speed <= 0:
        return None

    driver = resolve_driver_identity(
        best_lap.driver_number,
        driver_lookup,
        best_lap.session_key,
        session_driver_lookup,
    )
    return RaceHighlight(
        title="Maior Velocidade",
        value=format_speed(best_speed),
        driver_name=driver.full_name,
        driver_flag=driver.nationality_flag,
        driver_flag_url=driver.nationality_flag_url,
        team_name=driver.team_name,
        team_colour=driver.team_colour,
        detail=f"{speed_source} • Volta {best_lap.lap_number}",
    )


def _find_fastest_pit_highlight(
    pit_stops: list[PitStop],
    driver_lookup: dict[int, DriverIdentity],
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> RaceHighlight | None:
    stationary_stops = [
        p for p in pit_stops if p.stop_duration is not None and p.stop_duration > 0
    ]
    if stationary_stops:
        fastest = min(stationary_stops, key=lambda p: float(p.stop_duration or 999.0))
        duration = fastest.stop_duration
        source_label = "Parada nos boxes"
    else:
        lane_stops = [
            (p, p.pit_duration or p.lane_duration)
            for p in pit_stops
            if (p.pit_duration or p.lane_duration or 0) > 0
        ]
        if not lane_stops:
            return None
        fastest, duration = min(lane_stops, key=lambda item: float(item[1] or 999.0))
        source_label = "Pit lane"

    driver = resolve_driver_identity(
        fastest.driver_number,
        driver_lookup,
        fastest.session_key,
        session_driver_lookup,
    )
    return RaceHighlight(
        title="Pitstop Mais Rápido",
        value=format_pit_duration(duration),
        driver_name=driver.full_name,
        driver_flag=driver.nationality_flag,
        driver_flag_url=driver.nationality_flag_url,
        team_name=driver.team_name,
        team_colour=driver.team_colour,
        detail=f"{source_label} • Volta {fastest.lap_number}",
    )


def _find_biggest_gainer_highlight(
    classification: list[RaceClassificationRow],
) -> RaceHighlight | None:
    candidates = [
        row
        for row in classification
        if row.positions_gained is not None and row.status == "Finalizou"
    ]
    if not candidates:
        return None

    winner = max(
        candidates,
        key=lambda row: (
            row.positions_gained if row.positions_gained is not None else -999,
            -(row.position if row.position is not None else 999),
        ),
    )
    gained = winner.positions_gained or 0
    plural = "posição" if abs(gained) == 1 else "posições"
    value_text = f"+{gained} {plural}" if gained > 0 else f"{gained} {plural}"

    return RaceHighlight(
        title="Maior Ganho de Posições",
        value=value_text,
        driver_name=winner.driver.full_name,
        driver_flag=winner.driver.nationality_flag,
        driver_flag_url=winner.driver.nationality_flag_url,
        team_name=winner.driver.team_name,
        team_colour=winner.driver.team_colour,
        detail=f"Largou em {winner.grid_display} → P{winner.position}",
    )


def calculate_race_highlights(
    classification: list[RaceClassificationRow],
    laps: list[Lap],
    pit_stops: list[PitStop],
    driver_lookup: dict[int, DriverIdentity],
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> RaceHighlights:
    """Calcula os 4 destaques esportivos da corrida."""
    return RaceHighlights(
        fastest_lap=_find_fastest_lap_highlight(
            laps, driver_lookup, session_driver_lookup
        ),
        top_speed=_find_top_speed_highlight(laps, driver_lookup, session_driver_lookup),
        fastest_pit_stop=_find_fastest_pit_highlight(
            pit_stops, driver_lookup, session_driver_lookup
        ),
        biggest_gainer=_find_biggest_gainer_highlight(classification),
    )


def build_championship_standings(
    championship_drivers: list[ChampionshipDriver],
    driver_lookup: dict[int, DriverIdentity],
    limit: int | None = None,
) -> list[ChampionshipStandingRow]:
    """Constrói a classificação do campeonato de pilotos ordenada por posição/pontos."""
    sorted_entries = sorted(
        championship_drivers,
        key=lambda item: (
            item.position_current if item.position_current is not None else 999,
            -item.points_current,
            item.driver_number,
        ),
    )
    if limit is not None:
        sorted_entries = sorted_entries[:limit]

    standings: list[ChampionshipStandingRow] = []
    for idx, entry in enumerate(sorted_entries, start=1):
        driver = resolve_driver_identity(entry.driver_number, driver_lookup)
        pos = entry.position_current if entry.position_current is not None else idx
        pos_change: int | None = None
        if entry.position_start is not None and entry.position_current is not None:
            pos_change = entry.position_start - entry.position_current

        standings.append(
            ChampionshipStandingRow(
                position=pos,
                driver=driver,
                points=entry.points_current,
                points_start=entry.points_start,
                position_change=pos_change,
            )
        )

    return standings


def build_race_summary(
    meeting: Meeting,
    session: Session,
    results: list[SessionResult],
    starting_grid: list[StartingGridEntry],
    laps: list[Lap],
    pit_stops: list[PitStop],
    championship_drivers: list[ChampionshipDriver],
    driver_lookup: dict[int, DriverIdentity],
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> RaceSummary:
    """Agrega todos os blocos necessários para a Página 1 (Última Corrida)."""
    classification = build_race_classification(
        results=results,
        starting_grid=starting_grid,
        driver_lookup=driver_lookup,
        session_driver_lookup=session_driver_lookup,
    )
    podium = [row for row in classification if row.position in {1, 2, 3}][:3]
    highlights = calculate_race_highlights(
        classification=classification,
        laps=laps,
        pit_stops=pit_stops,
        driver_lookup=driver_lookup,
        session_driver_lookup=session_driver_lookup,
    )
    championship_top5 = build_championship_standings(
        championship_drivers=championship_drivers,
        driver_lookup=driver_lookup,
        limit=5,
    )
    return RaceSummary(
        meeting=meeting,
        session=session,
        podium=podium,
        highlights=highlights,
        classification=classification,
        championship_top5=championship_top5,
    )
