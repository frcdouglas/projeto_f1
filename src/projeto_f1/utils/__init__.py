"""Módulo de utilitários e configurações."""

from projeto_f1.utils.config import (
    AVAILABLE_YEARS,
    OPENF1_BASE_URL,
    PAGE_ICON,
    PAGE_TITLE,
    get_available_years,
)
from projeto_f1.utils.logger import get_logger

__all__ = [
    "AVAILABLE_YEARS",
    "OPENF1_BASE_URL",
    "PAGE_TITLE",
    "PAGE_ICON",
    "get_available_years",
    "get_logger",
]
