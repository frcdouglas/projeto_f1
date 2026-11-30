"""Testes unitários para o cliente de ingestão HTTP OpenF1Client."""

from typing import Any

import httpx
import pytest

from projeto_f1.ingestion.client import OpenF1Client
from projeto_f1.ingestion.exceptions import (
    OpenF1APIError,
    OpenF1ConnectionError,
)


def test_get_meetings_success(sample_meeting_payload: dict[str, Any]) -> None:
    """Verifica consulta de meetings com resposta 200."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert "year=2024" in str(request.url)
        return httpx.Response(200, json=[sample_meeting_payload])

    transport = httpx.MockTransport(handler)
    mock_http = httpx.Client(transport=transport, base_url="https://api.openf1.org/v1")

    client = OpenF1Client(client=mock_http)
    meetings = client.get_meetings(year=2024)
    assert len(meetings) == 1
    assert meetings[0].meeting_key == 1229
    assert meetings[0].circuit_short_name == "Interlagos"


def test_get_sessions_success(sample_session_payload: dict[str, Any]) -> None:
    """Verifica consulta de sessões com resposta 200."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert "meeting_key=1229" in str(request.url)
        return httpx.Response(200, json=[sample_session_payload])

    transport = httpx.MockTransport(handler)
    mock_http = httpx.Client(transport=transport, base_url="https://api.openf1.org/v1")

    client = OpenF1Client(client=mock_http)
    sessions = client.get_sessions(meeting_key=1229, session_type="Qualifying")
    assert len(sessions) == 1
    assert sessions[0].session_name == "Qualifying"


def test_get_drivers_success(sample_driver_payload: dict[str, Any]) -> None:
    """Verifica consulta de pilotos participantes com resposta 200."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert "session_key=9636" in str(request.url)
        return httpx.Response(200, json=[sample_driver_payload])

    transport = httpx.MockTransport(handler)
    mock_http = httpx.Client(transport=transport, base_url="https://api.openf1.org/v1")

    client = OpenF1Client(client=mock_http)
    drivers = client.get_drivers(session_key=9636)
    assert len(drivers) == 1
    assert drivers[0].full_name == "Max Verstappen"
    assert drivers[0].team_colour == "#3671C6"


def test_get_laps_success(sample_lap_payload: dict[str, Any]) -> None:
    """Verifica consulta de voltas com resposta 200."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert "session_key=9636" in str(request.url)
        return httpx.Response(200, json=[sample_lap_payload])

    transport = httpx.MockTransport(handler)
    mock_http = httpx.Client(transport=transport, base_url="https://api.openf1.org/v1")

    client = OpenF1Client(client=mock_http)
    laps = client.get_laps(session_key=9636)
    assert len(laps) == 1
    assert laps[0].lap_number == 12


def test_api_error_404_raises_openf1_api_error() -> None:
    """Verifica se respostas de erro HTTP (ex: 404) levantam OpenF1APIError."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, text="Recurso não encontrado")

    transport = httpx.MockTransport(handler)
    mock_http = httpx.Client(transport=transport, base_url="https://api.openf1.org/v1")

    client = OpenF1Client(client=mock_http)
    with pytest.raises(OpenF1APIError) as exc_info:
        client.get_meetings(year=1900)

    assert exc_info.value.status_code == 404


def test_connection_timeout_raises_openf1_connection_error() -> None:
    """Verifica se timeout na requisição levanta OpenF1ConnectionError."""

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.TimeoutException("Tempo limite excedido")

    transport = httpx.MockTransport(handler)
    mock_http = httpx.Client(transport=transport, base_url="https://api.openf1.org/v1")

    client = OpenF1Client(client=mock_http)
    with pytest.raises(OpenF1ConnectionError):
        client.get_meetings(year=2024)


def test_client_context_manager() -> None:
    """Testa a utilização do OpenF1Client como context manager."""
    with OpenF1Client() as client:
        assert client is not None
