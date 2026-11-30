"""Modelo de domínio para pilotos da Fórmula 1."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Driver(BaseModel):
    """Representa um piloto participante de uma sessão oficial."""

    model_config = ConfigDict(extra="ignore")

    driver_number: int = Field(..., description="Número de corrida do piloto")
    broadcast_name: str | None = Field(
        default=None, description="Nome exibido nas transmissões oficiais"
    )
    full_name: str = Field(
        default="Piloto Desconhecido", description="Nome completo do piloto"
    )
    name_acronym: str = Field(
        default="UNK", description="Sigla oficial de 3 letras do piloto"
    )
    team_name: str = Field(
        default="Escuderia Desconhecida", description="Nome oficial da escuderia"
    )
    team_colour: str = Field(
        default="#CCCCCC",
        description="Código hexadecimal de cor da equipe formatado com prefixo #",
    )
    first_name: str | None = Field(default=None, description="Primeiro nome")
    last_name: str | None = Field(default=None, description="Sobrenome")
    headshot_url: str | None = Field(
        default=None, description="URL da foto oficial do piloto"
    )
    country_code: str | None = Field(
        default=None, description="Código de nacionalidade do piloto"
    )
    session_key: int | None = Field(
        default=None, description="Chave da sessão em que participou"
    )
    meeting_key: int | None = Field(
        default=None, description="Chave do evento em que participou"
    )

    @field_validator("full_name", mode="before")
    @classmethod
    def normalize_full_name(cls, value: Any) -> str:
        if not value:
            return "Piloto Desconhecido"
        return str(value)

    @field_validator("name_acronym", mode="before")
    @classmethod
    def normalize_name_acronym(cls, value: Any) -> str:
        if not value:
            return "UNK"
        return str(value)

    @field_validator("team_name", mode="before")
    @classmethod
    def normalize_team_name(cls, value: Any) -> str:
        if not value:
            return "Escuderia Desconhecida"
        return str(value)

    @field_validator("team_colour", mode="before")
    @classmethod
    def normalize_team_colour(cls, value: str | None) -> str:
        """Garante que a cor da equipe esteja em formato hexadecimal com prefixo #."""
        if not value:
            return "#CCCCCC"
        cleaned = str(value).strip()
        if not cleaned:
            return "#CCCCCC"
        return cleaned if cleaned.startswith("#") else f"#{cleaned}"
