"""Modelo de domínio para sessões de pista da Fórmula 1."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Session(BaseModel):
    """Representa uma sessão individual de pista (ex: Classificação, Corrida)."""

    model_config = ConfigDict(extra="ignore")

    session_key: int = Field(..., description="Identificador único da sessão")
    meeting_key: int = Field(..., description="Chave do evento associado")
    session_name: str = Field(..., description="Nome da sessão (ex: Qualifying, Race)")
    session_type: str = Field(
        ..., description="Tipo da sessão (Practice, Qualifying, Race, Sprint)"
    )
    date_start: datetime | str | None = Field(
        default=None, description="Horário de abertura de pista"
    )
    date_end: datetime | str | None = Field(
        default=None, description="Horário de encerramento da pista"
    )
    gmt_offset: str | None = Field(default=None, description="Fuso horário local")
    circuit_key: int | None = Field(
        default=None, description="Código numérico do circuito"
    )
    circuit_short_name: str | None = Field(
        default=None, description="Nome curto do circuito"
    )
    country_code: str | None = Field(
        default=None, description="Código de 3 letras do país sede"
    )
    country_name: str | None = Field(default=None, description="Nome do país sede")
    location: str | None = Field(default=None, description="Cidade/local do circuito")
    year: int | None = Field(default=None, description="Ano da temporada")
    is_cancelled: bool = Field(
        default=False, description="Indica se a sessão foi cancelada"
    )
