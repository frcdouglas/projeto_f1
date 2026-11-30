"""Configurações globais da aplicação F1 Dashboard."""

import os

OPENF1_BASE_URL: str = os.getenv("OPENF1_BASE_URL", "https://api.openf1.org/v1")
DEFAULT_TIMEOUT_SECONDS: float = float(os.getenv("DEFAULT_TIMEOUT_SECONDS", "15.0"))
AVAILABLE_YEARS: list[int] = [2024, 2023]
PAGE_TITLE: str = "F1 Dashboard - Top 5 Voltas Mais Rápidas"
PAGE_ICON: str = "🏎️"
