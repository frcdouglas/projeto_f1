"""Cliente HTTP para consumo da API OpenF1."""

from typing import Any

import httpx

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.session import Session
from projeto_f1.ingestion.exceptions import (
    OpenF1APIError,
    OpenF1ConnectionError,
)
from projeto_f1.utils.config import DEFAULT_TIMEOUT_SECONDS, OPENF1_BASE_URL
from projeto_f1.utils.logger import get_logger

logger = get_logger(__name__)


class OpenF1Client:
    """Cliente HTTP síncrono para a API OpenF1."""

    def __init__(
        self,
        base_url: str = OPENF1_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        client: httpx.Client | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._external_client = client is not None
        self._client = client or httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={"Accept": "application/json"},
        )

    def close(self) -> None:
        """Encerra a conexão do cliente HTTP caso tenha sido criado internamente."""
        if not self._external_client:
            self._client.close()

    def __enter__(self) -> "OpenF1Client":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def _get(
        self, endpoint: str, params: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        """Executa uma requisição GET protegida contra falhas de rede e erros de API."""
        clean_params = {k: v for k, v in (params or {}).items() if v is not None}
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        logger.debug(f"GET {url} com parâmetros: {clean_params}")

        try:
            response = self._client.get(endpoint, params=clean_params)
        except httpx.TimeoutException as exc:
            msg = f"Tempo de resposta esgotado ao acessar endpoint '{endpoint}': {exc}"
            logger.error(msg)
            raise OpenF1ConnectionError(msg) from exc
        except httpx.RequestError as exc:
            msg = f"Erro de comunicação de rede ao acessar endpoint '{endpoint}': {exc}"
            logger.error(msg)
            raise OpenF1ConnectionError(msg) from exc

        if response.status_code >= 400:
            msg = f"Status {response.status_code} em '{endpoint}': {response.text}"
            logger.error(msg)
            raise OpenF1APIError(
                status_code=response.status_code, message=response.text
            )

        try:
            data = response.json()
            if not isinstance(data, list):
                logger.warning(
                    f"Payload inesperado recebido de '{endpoint}': {type(data)}"
                )
                return []
            return data
        except Exception as exc:
            msg = f"Falha ao decodificar JSON retornado por '{endpoint}': {exc}"
            logger.error(msg)
            raise OpenF1APIError(status_code=response.status_code, message=msg) from exc

    def get_meetings(self, year: int, country_name: str | None = None) -> list[Meeting]:
        """Consulta eventos (Grandes Prêmios) por ano e opcionalmente por país."""
        params: dict[str, Any] = {"year": year}
        if country_name:
            params["country_name"] = country_name

        raw_data = self._get("meetings", params=params)
        return [Meeting.model_validate(item) for item in raw_data]

    def get_sessions(
        self, meeting_key: int | str, session_type: str | None = None
    ) -> list[Session]:
        """Consulta sessões por meeting_key e opcionalmente tipo de sessão."""
        params: dict[str, Any] = {"meeting_key": meeting_key}
        if session_type:
            params["session_type"] = session_type

        raw_data = self._get("sessions", params=params)
        return [Session.model_validate(item) for item in raw_data]

    def get_drivers(self, session_key: int | str) -> list[Driver]:
        """Consulta os pilotos participantes de uma sessão específica."""
        params = {"session_key": session_key}
        raw_data = self._get("drivers", params=params)
        return [Driver.model_validate(item) for item in raw_data]

    def get_laps(
        self, session_key: int | str, driver_number: int | None = None
    ) -> list[Lap]:
        """Consulta todas as voltas registradas em uma sessão."""
        params: dict[str, Any] = {"session_key": session_key}
        if driver_number is not None:
            params["driver_number"] = driver_number

        raw_data = self._get("laps", params=params)
        return [Lap.model_validate(item) for item in raw_data]
