"""Processamento das voltas mais rápidas da temporada por GP (Página 3)."""

from collections import defaultdict

from projeto_f1.domain.analytics import (
    DriverFastestLapCount,
    DriverIdentity,
    FastestLapLeaderSummary,
    SeasonFastestLapRow,
)
from projeto_f1.domain.lap import Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.results import SessionResult
from projeto_f1.domain.session import Session
from projeto_f1.processing.filters import filter_valid_laps
from projeto_f1.processing.formatters import format_date_br, format_lap_time
from projeto_f1.processing.race_summary import (
    is_grand_prix_meeting,
    resolve_driver_identity,
)

CATEGORY_GP = "GP (Corrida)"
CATEGORY_QUALIFYING = "Classificação"
CATEGORY_PRACTICE = "Treino Livre"
ALL_FASTEST_LAP_CATEGORIES: list[str] = [
    CATEGORY_GP,
    CATEGORY_QUALIFYING,
    CATEGORY_PRACTICE,
]

_PRACTICE_NAMES: dict[str, str] = {
    "Practice 1": "Treino Livre 1 (FP1)",
    "Practice 2": "Treino Livre 2 (FP2)",
    "Practice 3": "Treino Livre 3 (FP3)",
}

_SESSION_SORT_ORDER: dict[str, int] = {
    "Practice 1": 1,
    "Practice 2": 2,
    "Practice 3": 3,
    "Qualifying": 4,
    "Race": 5,
}


def classify_gp_session(session: Session) -> tuple[str, str] | None:
    """Classifica uma sessão oficial de GP nas categorias suportadas na Página 3.

    Exclui sessões canceladas, Sprints, Classificação Sprint e dias de testes.
    """
    if session.is_cancelled:
        return None
    if session.session_type == "Race" and session.session_name == "Race":
        return CATEGORY_GP, "GP (Corrida)"
    if session.session_type == "Qualifying" and session.session_name == "Qualifying":
        return CATEGORY_QUALIFYING, "Classificação"
    if session.session_type == "Practice" and session.session_name in _PRACTICE_NAMES:
        return CATEGORY_PRACTICE, _PRACTICE_NAMES[session.session_name]
    return None


def extract_best_lap_from_laps(laps: list[Lap]) -> Lap | None:
    """Retorna a volta válida mais rápida de uma sessão a partir de /v1/laps."""
    valid_laps = filter_valid_laps(laps)
    if not valid_laps:
        return None
    return min(
        valid_laps,
        key=lambda lap: (
            lap.lap_duration if lap.lap_duration is not None else float("inf"),
            lap.lap_number,
        ),
    )


def extract_best_lap_from_session_results(
    results: list[SessionResult],
) -> tuple[int, float] | None:
    """Extrai (driver_number, melhor_tempo) de resultados de Classificação ou Treino.

    Em sessões de Classificação, `duration` pode ser uma lista [Q1, Q2, Q3];
    o algoritmo avalia o menor tempo válido entre todas as fases e pilotos.
    """
    best_driver: int | None = None
    best_duration: float = float("inf")

    for result in results:
        raw_duration = result.duration
        candidate: float | None = None

        if isinstance(raw_duration, int | float) and raw_duration > 0:
            candidate = float(raw_duration)
        elif isinstance(raw_duration, list):
            valid_times = [
                float(val)
                for val in raw_duration
                if isinstance(val, int | float) and val > 0
            ]
            if valid_times:
                candidate = min(valid_times)

        if candidate is not None and candidate < best_duration:
            best_duration = candidate
            best_driver = result.driver_number

    if best_driver is None or best_duration == float("inf"):
        return None
    return best_driver, best_duration


def build_season_fastest_laps(
    meetings: list[Meeting],
    sessions: list[Session],
    season_results: list[SessionResult],
    race_fastest_laps_by_session: dict[int, Lap | None],
    driver_lookup: dict[int, DriverIdentity],
    selected_categories: list[str] | None = None,
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> list[SeasonFastestLapRow]:
    """Constrói a tabela de voltas mais rápidas da temporada filtrada por categoria."""
    active_categories = set(selected_categories or [CATEGORY_GP])
    gp_meetings = {m.meeting_key: m for m in meetings if is_grand_prix_meeting(m)}

    results_by_session: dict[int, list[SessionResult]] = defaultdict(list)
    for result in season_results:
        results_by_session[result.session_key].append(result)

    candidate_sessions: list[tuple[Meeting, Session, str, str]] = []
    for session in sessions:
        meeting = gp_meetings.get(session.meeting_key)
        if meeting is None:
            continue
        classified = classify_gp_session(session)
        if classified is None:
            continue
        category, session_label = classified
        if category in active_categories:
            candidate_sessions.append((meeting, session, category, session_label))

    candidate_sessions.sort(
        key=lambda item: (
            str(item[0].date_start or ""),
            _SESSION_SORT_ORDER.get(item[1].session_name, 99),
            item[1].session_key,
        )
    )

    rows: list[SeasonFastestLapRow] = []
    for meeting, session, category, session_label in candidate_sessions:
        driver_number: int | None = None
        lap_duration: float | None = None
        lap_number: int | None = None

        if category == CATEGORY_GP:
            best_lap = race_fastest_laps_by_session.get(session.session_key)
            if best_lap is not None and best_lap.lap_duration is not None:
                driver_number = best_lap.driver_number
                lap_duration = best_lap.lap_duration
                lap_number = best_lap.lap_number
        else:
            session_res = results_by_session.get(session.session_key, [])
            extracted = extract_best_lap_from_session_results(session_res)
            if extracted is not None:
                driver_number, lap_duration = extracted

        if driver_number is None or lap_duration is None or lap_duration <= 0:
            continue

        driver = resolve_driver_identity(
            driver_number=driver_number,
            driver_lookup=driver_lookup,
            session_key=session.session_key,
            session_driver_lookup=session_driver_lookup,
        )
        rows.append(
            SeasonFastestLapRow(
                meeting_key=meeting.meeting_key,
                session_key=session.session_key,
                gp_name=meeting.meeting_name,
                gp_date=format_date_br(session.date_start or meeting.date_start),
                session_category=category,
                session_name=session_label,
                driver=driver,
                lap_duration=lap_duration,
                formatted_time=format_lap_time(lap_duration),
                lap_number=lap_number,
            )
        )

    return rows


def summarize_fastest_laps(
    rows: list[SeasonFastestLapRow],
) -> FastestLapLeaderSummary:
    """Calcula quem teve o maior número de voltas mais rápidas e estatísticas gerais."""
    if not rows:
        return FastestLapLeaderSummary()

    counts: dict[str, int] = defaultdict(int)
    latest_identity: dict[str, DriverIdentity] = {}
    best_time_by_driver: dict[str, float] = {}

    for row in rows:
        key = row.driver.full_name
        counts[key] += 1
        latest_identity[key] = row.driver
        prev_best = best_time_by_driver.get(key, float("inf"))
        if row.lap_duration < prev_best:
            best_time_by_driver[key] = row.lap_duration

    sorted_keys = sorted(
        counts.keys(),
        key=lambda key: (-counts[key], best_time_by_driver[key], key),
    )

    driver_counts = [
        DriverFastestLapCount(driver=latest_identity[key], count=counts[key])
        for key in sorted_keys
    ]
    max_count = driver_counts[0].count
    leaders = [item.driver for item in driver_counts if item.count == max_count]
    absolute_fastest = min(rows, key=lambda row: row.lap_duration)

    return FastestLapLeaderSummary(
        leaders=leaders,
        max_count=max_count,
        total_sessions=len(rows),
        different_drivers=len(driver_counts),
        driver_counts=driver_counts,
        absolute_fastest=absolute_fastest,
    )
