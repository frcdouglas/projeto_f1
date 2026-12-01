"""Modelo de domínio para eventos/meetings da Fórmula 1."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Meeting(BaseModel):
    """Representa um fim de semana de Grande Prêmio ou evento de testes."""

    model_config = ConfigDict(extra="ignore")

    meeting_key: int = Field(..., description="Identificador único da reunião/evento")
    meeting_name: str = Field(..., description="Nome comum do evento")
    meeting_official_name: str | None = Field(
        default=None, description="Nome comercial oficial do evento"
    )
    circuit_key: int = Field(..., description="Identificador único do circuito")
    circuit_short_name: str = Field(..., description="Nome curto do circuito")
    circuit_type: str | None = Field(
        default=None, description="Tipo da pista (Permanent, Street, etc.)"
    )
    country_key: int | None = Field(default=None, description="Código do país")
    country_code: str | None = Field(
        default=None, description="Código ISO de 3 letras do país"
    )
    country_name: str = Field(..., description="Nome do país sede")
    date_start: datetime | str | None = Field(
        default=None, description="Data e hora de início do evento"
    )
    date_end: datetime | str | None = Field(
        default=None, description="Data e hora de término do evento"
    )
    gmt_offset: str | None = Field(default=None, description="Deslocamento GMT local")
    year: int | None = Field(default=None, description="Ano da temporada")
    location: str | None = Field(default=None, description="Cidade/local do circuito")
    country_flag: str | None = Field(
        default=None, description="URL da bandeira oficial do país sede"
    )
    circuit_image: str | None = Field(
        default=None, description="URL do traçado oficial do circuito"
    )
    is_cancelled: bool = Field(
        default=False, description="Indica se o evento foi cancelado"
    )
