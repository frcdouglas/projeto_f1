"""Modelos analíticos agregados para as páginas do F1 Dashboard."""

from pydantic import BaseModel, ConfigDict, Field

from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.session import Session


class DriverIdentity(BaseModel):
    """Dados consolidados do piloto incluindo nacionalidade e bandeira."""

    model_config = ConfigDict(extra="ignore")

    driver_number: int
    full_name: str
    name_acronym: str
    team_name: str
    team_colour: str = "#CCCCCC"
    headshot_url: str | None = None
    country_code: str | None = None
    nationality_flag: str = "🏳️"
    nationality_flag_url: str | None = None
    nationality_name: str = "Não informada"

    @property
    def nationality_display(self) -> str:
        """Retorna bandeira e nome do país (ex.: '🇧🇷 Brasil')."""
        return f"{self.nationality_flag} {self.nationality_name}"

    @property
    def short_label_with_flag(self) -> str:
        """Retorna bandeira e sigla oficial (ex.: '🇧🇷 BOR')."""
        return f"{self.nationality_flag} {self.name_acronym}"


class RaceClassificationRow(BaseModel):
    """Linha da tabela de classificação oficial de um Grande Prêmio."""

    model_config = ConfigDict(extra="ignore")

    position: int | None = None
    position_display: str
    driver: DriverIdentity
    grid_position: int | None = None
    grid_display: str
    positions_gained: int | None = None
    positions_gained_display: str
    time_or_gap: str
    points: float = 0.0
    status: str = "Finalizou"


class RaceHighlight(BaseModel):
    """Destaque estatístico individual de uma corrida."""

    model_config = ConfigDict(extra="ignore")

    title: str
    value: str
    driver_name: str
    driver_flag: str
    driver_flag_url: str | None = None
    team_name: str
    team_colour: str = "#E10600"
    detail: str = ""


class RaceHighlights(BaseModel):
    """Conjunto dos 4 principais destaques de uma corrida."""

    model_config = ConfigDict(extra="ignore")

    fastest_lap: RaceHighlight | None = None
    top_speed: RaceHighlight | None = None
    fastest_pit_stop: RaceHighlight | None = None
    biggest_gainer: RaceHighlight | None = None


class ChampionshipStandingRow(BaseModel):
    """Posição de um piloto na classificação do campeonato."""

    model_config = ConfigDict(extra="ignore")

    position: int
    driver: DriverIdentity
    points: float
    points_start: float = 0.0
    position_change: int | None = None


class RaceSummary(BaseModel):
    """Resumo completo da última corrida para a Página 1."""

    model_config = ConfigDict(extra="ignore")

    meeting: Meeting
    session: Session
    podium: list[RaceClassificationRow] = Field(default_factory=list)
    highlights: RaceHighlights = Field(default_factory=RaceHighlights)
    classification: list[RaceClassificationRow] = Field(default_factory=list)
    championship_top5: list[ChampionshipStandingRow] = Field(default_factory=list)


class GrandPrixWinnerRow(BaseModel):
    """Registro de vencedor de um Grande Prêmio da temporada."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int
    gp_name: str
    date_display: str
    date_sort: str
    winner: DriverIdentity


class SeasonSummary(BaseModel):
    """Resumo consolidado da temporada para a Página 2."""

    model_config = ConfigDict(extra="ignore")

    year: int
    races_completed: int = 0
    races_scheduled: int = 0
    sprint_races_completed: int = 0
    sprint_races_scheduled: int = 0
    different_winners: int = 0
    leader_points: float = 0.0
    leader_name: str = "--"
    leader_flag: str = "🏁"
    leader_flag_url: str | None = None
    driver_standings: list[ChampionshipStandingRow] = Field(default_factory=list)
    gp_winners: list[GrandPrixWinnerRow] = Field(default_factory=list)


class SeasonFastestLapRow(BaseModel):
    """Melhor volta registrada em uma sessão de um Grande Prêmio da temporada."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int
    session_key: int
    gp_name: str
    gp_date: str
    session_category: str
    session_name: str
    driver: DriverIdentity
    lap_duration: float
    formatted_time: str
    lap_number: int | None = None


class DriverFastestLapCount(BaseModel):
    """Contagem agregada de voltas mais rápidas por piloto."""

    model_config = ConfigDict(extra="ignore")

    driver: DriverIdentity
    count: int


class FastestLapLeaderSummary(BaseModel):
    """Resumo estatístico de voltas mais rápidas da temporada para a Página 3."""

    model_config = ConfigDict(extra="ignore")

    leaders: list[DriverIdentity] = Field(default_factory=list)
    max_count: int = 0
    total_sessions: int = 0
    different_drivers: int = 0
    driver_counts: list[DriverFastestLapCount] = Field(default_factory=list)
    absolute_fastest: SeasonFastestLapRow | None = None
