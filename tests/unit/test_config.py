"""Testes unitários para configurações globais da aplicação."""

from datetime import date

from projeto_f1.utils.config import (
    AVAILABLE_YEARS,
    OPENF1_FIRST_YEAR,
    get_available_years,
)


def test_get_available_years_explicit_range() -> None:
    """Verifica geração decrescente de anos dentro de um intervalo informado."""
    assert get_available_years(start_year=2023, end_year=2026) == [
        2026,
        2025,
        2024,
        2023,
    ]


def test_get_available_years_default_includes_current_year() -> None:
    """Verifica se a lista padrão inclui do ano inicial (2023) até o ano atual."""
    current_year = date.today().year
    years = get_available_years()
    assert years[0] == max(current_year, OPENF1_FIRST_YEAR)
    assert years[-1] == OPENF1_FIRST_YEAR
    assert years == AVAILABLE_YEARS


def test_get_available_years_end_before_start() -> None:
    """Garante retorno seguro caso o ano final seja menor que o inicial."""
    assert get_available_years(start_year=2023, end_year=2020) == [2023]
