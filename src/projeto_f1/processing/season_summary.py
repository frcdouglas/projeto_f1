"""Processamento do resumo consolidado da temporada (Página 2)."""

from collections import defaultdict

from projeto_f1.domain.analytics import (
    ChampionshipStandingRow,
    DriverIdentity,
    GrandPrixWinnerRow,
    SeasonSummary,
)
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.results import ChampionshipDriver, SessionResult
from projeto_f1.domain.session import Session
from projeto_f1.processing.formatters import format_date_br
from projeto_f1.processing.race_summary import (
    build_championship_standings,
    is_grand_prix_meeting,
    resolve_driver_identity,
)


def _fallback_standings_from_results(
    season_results: list[SessionResult],
    race_and_sprint_keys: set[int],
    driver_lookup: dict[int, DriverIdentity],
) -> list[ChampionshipStandingRow]:
    """Fallback caso /v1/championship_drivers não retorne dados para a sessão."""
    totals: dict[int, float] = defaultdict(float)
    for result in season_results:
        if result.session_key in race_and_sprint_keys:
            totals[result.driver_number] += result.points

    ordered = sorted(totals.items(), key=lambda item: (-item[1], item[0]))
    return [
        ChampionshipStandingRow(
            position=idx,
            driver=resolve_driver_identity(driver_number, driver_lookup),
            points=points,
        )
        for idx, (driver_number, points) in enumerate(ordered, start=1)
    ]


def build_season_summary(
    year: int,
    meetings: list[Meeting],
    sessions: list[Session],
    season_results: list[SessionResult],
    championship_drivers: list[ChampionshipDriver],
    driver_lookup: dict[int, DriverIdentity],
    session_driver_lookup: dict[tuple[int, int], DriverIdentity] | None = None,
) -> SeasonSummary:
    """Agrega KPIs, pontuação do campeonato e tabela de vencedores da temporada."""
    gp_meetings = {m.meeting_key: m for m in meetings if is_grand_prix_meeting(m)}

    gp_race_sessions: list[Session] = []
    sprint_sessions: list[Session] = []
    for session in sessions:
        if session.is_cancelled or session.meeting_key not in gp_meetings:
            continue
        if session.session_type == "Race" and session.session_name == "Race":
            gp_race_sessions.append(session)
        elif session.session_type == "Race" and session.session_name == "Sprint":
            sprint_sessions.append(session)

    gp_race_sessions.sort(
        key=lambda s: (str(s.date_start or ""), s.session_key),
    )

    winners_by_session: dict[int, SessionResult] = {}
    for result in season_results:
        if result.position == 1:
            winners_by_session[result.session_key] = result

    gp_winners: list[GrandPrixWinnerRow] = []
    for race_session in gp_race_sessions:
        winner_result = winners_by_session.get(race_session.session_key)
        if winner_result is None:
            continue
        meeting = gp_meetings[race_session.meeting_key]
        winner_driver = resolve_driver_identity(
            driver_number=winner_result.driver_number,
            driver_lookup=driver_lookup,
            session_key=race_session.session_key,
            session_driver_lookup=session_driver_lookup,
        )
        date_raw = race_session.date_start or meeting.date_start
        gp_winners.append(
            GrandPrixWinnerRow(
                meeting_key=meeting.meeting_key,
                gp_name=meeting.meeting_name,
                date_display=format_date_br(date_raw),
                date_sort=str(date_raw or ""),
                winner=winner_driver,
            )
        )

    sprint_completed = sum(
        1 for sprint in sprint_sessions if sprint.session_key in winners_by_session
    )
    different_winners = len({row.winner.full_name for row in gp_winners})

    if championship_drivers:
        driver_standings = build_championship_standings(
            championship_drivers=championship_drivers,
            driver_lookup=driver_lookup,
            limit=None,
        )
    else:
        valid_scoring_keys = {
            s.session_key for s in (*gp_race_sessions, *sprint_sessions)
        }
        driver_standings = _fallback_standings_from_results(
            season_results=season_results,
            race_and_sprint_keys=valid_scoring_keys,
            driver_lookup=driver_lookup,
        )

    leader_points = driver_standings[0].points if driver_standings else 0.0
    leader_name = driver_standings[0].driver.full_name if driver_standings else "--"
    leader_flag = (
        driver_standings[0].driver.nationality_flag if driver_standings else "🏁"
    )
    leader_flag_url = (
        driver_standings[0].driver.nationality_flag_url if driver_standings else None
    )

    return SeasonSummary(
        year=year,
        races_completed=len(gp_winners),
        races_scheduled=len(gp_race_sessions),
        sprint_races_completed=sprint_completed,
        sprint_races_scheduled=len(sprint_sessions),
        different_winners=different_winners,
        leader_points=leader_points,
        leader_name=leader_name,
        leader_flag=leader_flag,
        leader_flag_url=leader_flag_url,
        driver_standings=driver_standings,
        gp_winners=gp_winners,
    )
