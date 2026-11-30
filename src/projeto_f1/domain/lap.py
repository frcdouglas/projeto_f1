"""Modelos de domínio para voltas e resultados enriquecidos."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from projeto_f1.domain.driver import Driver


class Lap(BaseModel):
    """Representa uma volta individual registrada na sessão oficial."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int = Field(..., description="Identificador da reunião/evento")
    session_key: int = Field(..., description="Identificador único da sessão")
    driver_number: int = Field(..., description="Número do piloto")
    lap_number: int = Field(..., description="Número sequencial da volta")
    lap_duration: float | None = Field(
        default=None, description="Duração total da volta em segundos"
    )
    duration_sector_1: float | None = Field(
        default=None, description="Tempo do setor 1 em segundos"
    )
    duration_sector_2: float | None = Field(
        default=None, description="Tempo do setor 2 em segundos"
    )
    duration_sector_3: float | None = Field(
        default=None, description="Tempo do setor 3 em segundos"
    )
    is_pit_out_lap: bool = Field(
        default=False, description="Indica se a volta foi de saída do pit lane"
    )
    i1_speed: float | int | None = Field(
        default=None, description="Velocidade no intermediário 1 (km/h)"
    )
    i2_speed: float | int | None = Field(
        default=None, description="Velocidade no intermediário 2 (km/h)"
    )
    st_speed: float | int | None = Field(
        default=None, description="Velocidade aferida no Speed Trap (km/h)"
    )
    date_start: datetime | str | None = Field(
        default=None, description="Data e hora de início da volta"
    )
    segments_sector_1: list[int | None] = Field(
        default_factory=list, description="Status de mini-setores 1"
    )
    segments_sector_2: list[int | None] = Field(
        default_factory=list, description="Status de mini-setores 2"
    )
    segments_sector_3: list[int | None] = Field(
        default_factory=list, description="Status de mini-setores 3"
    )

    @field_validator("is_pit_out_lap", mode="before")
    @classmethod
    def normalize_is_pit_out_lap(cls, value: Any) -> bool:
        """Garante valor booleano para is_pit_out_lap mesmo se a API retornar None."""
        if value is None:
            return False
        return bool(value)

    @field_validator(
        "segments_sector_1", "segments_sector_2", "segments_sector_3", mode="before"
    )
    @classmethod
    def normalize_segments(cls, value: Any) -> list[int | None]:
        """Garante tratamento seguro de mini-setores nulos ou listas vazias."""
        if value is None:
            return []
        if isinstance(value, list):
            return value
        return []


class EnrichedLap(BaseModel):
    """Representa uma volta classificada e associada aos dados completos do piloto."""

    model_config = ConfigDict(extra="ignore")

    position: int = Field(..., description="Posição no ranking (1 a 5)")
    driver_number: int = Field(..., description="Número do piloto")
    lap_number: int = Field(..., description="Número da volta rápida")
    lap_duration: float = Field(..., description="Tempo de volta em segundos")
    formatted_time: str = Field(
        ..., description="Tempo formatado no padrão M:SS.mmm (ex: 1:12.584)"
    )
    gap_to_leader: str = Field(
        ..., description="Diferença para a melhor volta (+0.125s ou 'LÍDER')"
    )
    duration_sector_1: float | None = Field(
        default=None, description="Duração do setor 1 em segundos"
    )
    duration_sector_2: float | None = Field(
        default=None, description="Duração do setor 2 em segundos"
    )
    duration_sector_3: float | None = Field(
        default=None, description="Duração do setor 3 em segundos"
    )
    s1_formatted: str = Field(default="--", description="Setor 1 formatado em segundos")
    s2_formatted: str = Field(default="--", description="Setor 2 formatado em segundos")
    s3_formatted: str = Field(default="--", description="Setor 3 formatado em segundos")
    st_speed: float | int | None = Field(
        default=None, description="Velocidade aferida no Speed Trap"
    )
    driver: Driver = Field(..., description="Dados completos cadastrais do piloto")
