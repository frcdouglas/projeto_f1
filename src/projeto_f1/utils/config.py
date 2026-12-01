"""Configurações globais da aplicação F1 Dashboard."""

import os
from datetime import date

OPENF1_BASE_URL: str = os.getenv("OPENF1_BASE_URL", "https://api.openf1.org/v1")
DEFAULT_TIMEOUT_SECONDS: float = float(os.getenv("DEFAULT_TIMEOUT_SECONDS", "15.0"))
OPENF1_FIRST_YEAR: int = 2023
PAGE_TITLE: str = "F1 Dashboard - Top 5 Voltas Mais Rápidas"
PAGE_ICON: str = "🏎️"


def get_available_years(
    start_year: int = OPENF1_FIRST_YEAR, end_year: int | None = None
) -> list[int]:
    """Retorna a lista de temporadas disponíveis em ordem decrescente."""
    final_year = end_year if end_year is not None else date.today().year
    if final_year < start_year:
        return [start_year]
    return list(range(final_year, start_year - 1, -1))


AVAILABLE_YEARS: list[int] = get_available_years()
