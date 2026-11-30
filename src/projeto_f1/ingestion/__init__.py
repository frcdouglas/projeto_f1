"""Módulo de ingestão e comunicação com a API OpenF1."""

from projeto_f1.ingestion.client import OpenF1Client
from projeto_f1.ingestion.exceptions import (
    OpenF1APIError,
    OpenF1BaseError,
    OpenF1ConnectionError,
    ResourceNotFoundError,
)

__all__ = [
    "OpenF1Client",
    "OpenF1BaseError",
    "OpenF1ConnectionError",
    "OpenF1APIError",
    "ResourceNotFoundError",
]
