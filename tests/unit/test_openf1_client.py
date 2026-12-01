"""Testes unitários para o cliente de ingestão HTTP OpenF1Client."""

from typing import Any
from unittest.mock import patch
from urllib.parse import unquote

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


def test_get_sessions_by_year_success(sample_session_payload: dict[str, Any]) -> None:
    """Verifica consulta em lote de sessões por temporada."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert "year=2026" in str(request.url)
        assert "session_type=Race" in str(request.url)
        assert "session_name=Race" in str(request.url)
        return httpx.Response(200, json=[sample_session_payload])

    mock_http = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.openf1.org/v1"
    )
    client = OpenF1Client(client=mock_http)
    sessions = client.get_sessions_by_year(
        year=2026, session_type="Race", session_name="Race"
    )
    assert len(sessions) == 1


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


def test_get_drivers_by_meeting_range(sample_driver_payload: dict[str, Any]) -> None:
    """Verifica consulta de pilotos com operadores relacionais de meeting_key."""

    def handler(request: httpx.Request) -> httpx.Response:
        url = unquote(str(request.url))
        assert "meeting_key>=1279" in url
        assert "meeting_key<=1308" in url
        return httpx.Response(200, json=[sample_driver_payload])

    mock_http = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.openf1.org/v1"
    )
    client = OpenF1Client(client=mock_http)
    drivers = client.get_drivers_by_meeting_range(1279, 1308)
    assert len(drivers) == 1


def test_get_laps_success(sample_lap_payload: dict[str, Any]) -> None:
    """Verifica consulta de voltas com resposta 200 e filtro is_pit_out_lap."""

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        assert "session_key=9636" in url
        assert "is_pit_out_lap=false" in url
        return httpx.Response(200, json=[sample_lap_payload])

    transport = httpx.MockTransport(handler)
    mock_http = httpx.Client(transport=transport, base_url="https://api.openf1.org/v1")

    client = OpenF1Client(client=mock_http)
    laps = client.get_laps(session_key=9636, is_pit_out_lap=False)
    assert len(laps) == 1
    assert laps[0].lap_number == 12


def test_get_session_results_grid_pit_and_championship() -> None:
    """Verifica consumo dos endpoints session_result, starting_grid, pit e champ."""

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/session_result"):
            return httpx.Response(
                200,
                json=[
                    {
                        "meeting_key": 1301,
                        "session_key": 11428,
                        "driver_number": 12,
                        "position": 1,
                        "points": 25.0,
                        "duration": 5038.209,
                        "gap_to_leader": 0,
                    }
                ],
            )
        if path.endswith("/starting_grid"):
            return httpx.Response(
                200,
                json=[
                    {
                        "meeting_key": 1301,
                        "session_key": 11424,
                        "driver_number": 12,
                        "position": 3,
                        "lap_duration": 81.9,
                    }
                ],
            )
        if path.endswith("/pit"):
            return httpx.Response(
                200,
                json=[
                    {
                        "meeting_key": 1301,
                        "session_key": 11428,
                        "driver_number": 12,
                        "lap_number": 20,
                        "stop_duration": 2.2,
                        "pit_duration": 23.4,
                    }
                ],
            )
        if path.endswith("/championship_drivers"):
            return httpx.Response(
                200,
                json=[
                    {
                        "meeting_key": 1301,
                        "session_key": 11428,
                        "driver_number": 12,
                        "position_start": 1,
                        "position_current": 1,
                        "points_start": 402.0,
                        "points_current": 427.0,
                    }
                ],
            )
        return httpx.Response(404)

    mock_http = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.openf1.org/v1"
    )
    client = OpenF1Client(client=mock_http)

    res = client.get_session_results(min_meeting_key=1279, max_meeting_key=1308)
    assert len(res) == 1 and res[0].position == 1

    grid = client.get_starting_grid(session_key=11424)
    assert len(grid) == 1 and grid[0].position == 3

    pits = client.get_pit_stops(session_key=11428)
    assert len(pits) == 1 and pits[0].stop_duration == 2.2

    champ = client.get_championship_drivers(session_key=11428)
    assert len(champ) == 1 and champ[0].points_current == 427.0


def test_optional_endpoint_returns_empty_on_404() -> None:
    """Verifica que endpoints opcionais retornam lista vazia em 404."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"detail": "No results found."})

    mock_http = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.openf1.org/v1"
    )
    client = OpenF1Client(client=mock_http)

    assert client.get_session_results(session_key=99999) == []
    assert client.get_starting_grid(meeting_key=99999) == []
    assert client.get_pit_stops(session_key=99999) == []
    assert client.get_championship_drivers(session_key=99999) == []


def test_retry_on_429_rate_limit(sample_meeting_payload: dict[str, Any]) -> None:
    """Verifica retentativa automática quando a API retorna HTTP 429."""
    calls = {"count": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["count"] += 1
        if calls["count"] == 1:
            return httpx.Response(429, headers={"Retry-After": "0.01"})
        return httpx.Response(200, json=[sample_meeting_payload])

    mock_http = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.openf1.org/v1"
    )
    client = OpenF1Client(client=mock_http, max_retries=2)
    with patch("projeto_f1.ingestion.client.time.sleep") as mock_sleep:
        meetings = client.get_meetings(year=2024)

    assert len(meetings) == 1
    assert calls["count"] == 2
    mock_sleep.assert_called_once()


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
