"""Modelos de domínio para resultados, grid de largada, pit stops e campeonato."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SessionResult(BaseModel):
    """Representa o resultado oficial de um piloto na sessão (/v1/session_result)."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int = Field(..., description="Identificador do evento")
    session_key: int = Field(..., description="Identificador da sessão")
    driver_number: int = Field(..., description="Número do carro do piloto")
    position: int | None = Field(
        default=None, description="Posição final classificada na sessão"
    )
    number_of_laps: int | None = Field(
        default=None, description="Total de voltas completadas"
    )
    points: float = Field(default=0.0, description="Pontos conquistados na sessão")
    dnf: bool = Field(default=False, description="Indica abandono (Did Not Finish)")
    dns: bool = Field(default=False, description="Indica não largada (Did Not Start)")
    dsq: bool = Field(
        default=False, description="Indica desclassificação (Disqualified)"
    )
    duration: float | list[float | None] | None = Field(
        default=None,
        description="Tempo total da corrida ou melhores tempos de Q1/Q2/Q3 em segundos",
    )
    gap_to_leader: float | str | list[float | str | None] | None = Field(
        default=None, description="Diferença para o líder em segundos ou voltas"
    )

    @field_validator("position", mode="before")
    @classmethod
    def normalize_position(cls, value: Any) -> int | None:
        """Normaliza posições não numéricas (ex.: 'RT', 'NC', 'DNF') para None."""
        if value is None or isinstance(value, bool):
            return None
        if isinstance(value, int):
            return value
        text = str(value).strip()
        if text.isdigit():
            return int(text)
        return None

    @field_validator("points", mode="before")
    @classmethod
    def normalize_points(cls, value: Any) -> float:
        if value is None:
            return 0.0
        return float(value)

    @field_validator("dnf", "dns", "dsq", mode="before")
    @classmethod
    def normalize_flags(cls, value: Any) -> bool:
        if value is None:
            return False
        return bool(value)


class StartingGridEntry(BaseModel):
    """Representa a posição de largada de um piloto (/v1/starting_grid)."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int = Field(..., description="Identificador do evento")
    session_key: int = Field(
        ..., description="Identificador da sessão classificatória de origem"
    )
    driver_number: int = Field(..., description="Número do piloto")
    position: int = Field(..., description="Posição oficial no grid de largada")
    lap_duration: float | None = Field(
        default=None, description="Tempo de volta classificatório em segundos"
    )


class PitStop(BaseModel):
    """Representa uma parada nos boxes registrada em uma sessão (/v1/pit)."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int = Field(..., description="Identificador do evento")
    session_key: int = Field(..., description="Identificador da sessão")
    driver_number: int = Field(..., description="Número do piloto")
    lap_number: int = Field(..., description="Volta em que ocorreu o pit stop")
    stop_duration: float | None = Field(
        default=None, description="Tempo parado na área de troca de pneus (s)"
    )
    lane_duration: float | None = Field(
        default=None, description="Tempo total percorrido no pit lane (s)"
    )
    pit_duration: float | None = Field(
        default=None, description="Duração total da passagem pelo pit lane (s)"
    )
    date: datetime | str | None = Field(
        default=None, description="Timestamp da parada nos boxes"
    )


class ChampionshipDriver(BaseModel):
    """Representa a pontuação de um piloto no campeonato (/v1/championship_drivers)."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int = Field(..., description="Identificador do evento")
    session_key: int = Field(..., description="Identificador da sessão")
    driver_number: int = Field(..., description="Número do piloto")
    position_start: int | None = Field(
        default=None, description="Posição no campeonato antes da sessão"
    )
    position_current: int | None = Field(
        default=None, description="Posição no campeonato após a sessão"
    )
    points_start: float = Field(default=0.0, description="Pontuação antes da sessão")
    points_current: float = Field(default=0.0, description="Pontuação após a sessão")

    @field_validator("position_start", "position_current", mode="before")
    @classmethod
    def normalize_championship_position(cls, value: Any) -> int | None:
        if value is None or isinstance(value, bool):
            return None
        if isinstance(value, int):
            return value
        text = str(value).strip()
        if text.isdigit():
            return int(text)
        return None

    @field_validator("points_start", "points_current", mode="before")
    @classmethod
    def normalize_championship_points(cls, value: Any) -> float:
        if value is None:
            return 0.0
        return float(value)
