"""Módulo de utilitários e configurações."""

from projeto_f1.utils.config import (
    API_MAX_RETRIES,
    API_MIN_REQUEST_INTERVAL,
    AVAILABLE_YEARS,
    OPENF1_BASE_URL,
    PAGE_ICON,
    PAGE_TITLE,
    get_available_years,
)
from projeto_f1.utils.logger import get_logger
from projeto_f1.utils.nationalities import (
    format_flag_img_html,
    get_country_flag,
    get_country_flag_url,
    get_country_info,
    resolve_driver_nationality,
)

__all__ = [
    "API_MAX_RETRIES",
    "API_MIN_REQUEST_INTERVAL",
    "AVAILABLE_YEARS",
    "OPENF1_BASE_URL",
    "PAGE_TITLE",
    "PAGE_ICON",
    "format_flag_img_html",
    "get_available_years",
    "get_country_flag",
    "get_country_flag_url",
    "get_country_info",
    "get_logger",
    "resolve_driver_nationality",
]
