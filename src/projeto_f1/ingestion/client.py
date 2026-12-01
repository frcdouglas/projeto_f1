"""Cliente HTTP para consumo da API OpenF1."""

import time
from typing import Any
from urllib.parse import urlencode

import httpx

from projeto_f1.domain.driver import Driver
from projeto_f1.domain.lap import Lap
from projeto_f1.domain.meeting import Meeting
from projeto_f1.domain.results import (
    ChampionshipDriver,
    PitStop,
    SessionResult,
    StartingGridEntry,
)
from projeto_f1.domain.session import Session
from projeto_f1.ingestion.exceptions import (
    OpenF1APIError,
    OpenF1ConnectionError,
)
from projeto_f1.utils.config import (
    API_MAX_RETRIES,
    API_MIN_REQUEST_INTERVAL,
    DEFAULT_TIMEOUT_SECONDS,
    OPENF1_BASE_URL,
)
from projeto_f1.utils.logger import get_logger

logger = get_logger(__name__)


class OpenF1Client:
    """Cliente HTTP síncrono resiliente para a API OpenF1."""

    def __init__(
        self,
        base_url: str = OPENF1_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        client: httpx.Client | None = None,
        min_request_interval: float | None = None,
        max_retries: int = API_MAX_RETRIES,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._external_client = client is not None
        self._min_request_interval = (
            0.0
            if min_request_interval is None and self._external_client
            else (
                API_MIN_REQUEST_INTERVAL
                if min_request_interval is None
                else max(0.0, min_request_interval)
            )
        )
        self._max_retries = max(0, max_retries)
        self._last_request_ts: float = 0.0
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

    def _throttle(self) -> None:
        """Aplica espaçamento mínimo entre requisições para respeitar o rate limit."""
        if self._min_request_interval <= 0:
            return
        elapsed = time.monotonic() - self._last_request_ts
        if self._last_request_ts > 0 and elapsed < self._min_request_interval:
            time.sleep(self._min_request_interval - elapsed)
        self._last_request_ts = time.monotonic()

    @staticmethod
    def _build_query_url(
        endpoint: str,
        params: dict[str, Any] | None = None,
        raw_filters: list[str] | None = None,
    ) -> str:
        """Monta endpoint com filtros padrão e operadores relacionais da OpenF1."""
        clean_params = {k: v for k, v in (params or {}).items() if v is not None}
        parts: list[str] = []
        if clean_params:
            parts.append(urlencode(clean_params))
        if raw_filters:
            parts.extend(raw_filters)
        if not parts:
            return endpoint.lstrip("/")
        return f"{endpoint.lstrip('/')}?{'&'.join(parts)}"

    def _get(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
        raw_filters: list[str] | None = None,
        allow_not_found: bool = False,
    ) -> list[dict[str, Any]]:
        """Executa requisição GET com retry para 429 e tratamento de erros."""
        target = self._build_query_url(endpoint, params=params, raw_filters=raw_filters)
        url = f"{self.base_url}/{target}"
        logger.debug(f"GET {url}")

        response: httpx.Response | None = None
        for attempt in range(self._max_retries + 1):
            self._throttle()
            try:
                response = self._client.get(target)
            except httpx.TimeoutException as exc:
                msg = (
                    f"Tempo de resposta esgotado ao acessar endpoint "
                    f"'{endpoint}': {exc}"
                )
                logger.error(msg)
                raise OpenF1ConnectionError(msg) from exc
            except httpx.RequestError as exc:
                msg = (
                    f"Erro de comunicação de rede ao acessar endpoint "
                    f"'{endpoint}': {exc}"
                )
                logger.error(msg)
                raise OpenF1ConnectionError(msg) from exc

            if response.status_code == 429 and attempt < self._max_retries:
                retry_after = response.headers.get("Retry-After")
                try:
                    wait_seconds = float(retry_after) if retry_after else 0.0
                except ValueError:
                    wait_seconds = 0.0
                delay = max(wait_seconds, 1.0 * (attempt + 1))
                logger.warning(
                    f"Rate limit (429) em '{endpoint}'. "
                    f"Aguardando {delay:.1f}s (tentativa {attempt + 1})."
                )
                time.sleep(delay)
                continue
            break

        assert response is not None

        if response.status_code == 404 and allow_not_found:
            logger.debug(f"Sem registros (404) para '{target}'.")
            return []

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

    def get_sessions_by_year(
        self,
        year: int,
        session_type: str | None = None,
        session_name: str | None = None,
    ) -> list[Session]:
        """Consulta todas as sessões de uma temporada em uma única chamada."""
        params: dict[str, Any] = {"year": year}
        if session_type:
            params["session_type"] = session_type
        if session_name:
            params["session_name"] = session_name

        raw_data = self._get("sessions", params=params, allow_not_found=True)
        return [Session.model_validate(item) for item in raw_data]

    def get_drivers(self, session_key: int | str) -> list[Driver]:
        """Consulta os pilotos participantes de uma sessão específica."""
        params = {"session_key": session_key}
        raw_data = self._get("drivers", params=params)
        return [Driver.model_validate(item) for item in raw_data]

    def get_drivers_by_meeting_range(
        self, min_meeting_key: int, max_meeting_key: int
    ) -> list[Driver]:
        """Consulta em lote os pilotos de todos os eventos no intervalo informado."""
        raw_filters = [
            f"meeting_key>={min_meeting_key}",
            f"meeting_key<={max_meeting_key}",
        ]
        raw_data = self._get("drivers", raw_filters=raw_filters, allow_not_found=True)
        return [Driver.model_validate(item) for item in raw_data]

    def get_laps(
        self,
        session_key: int | str,
        driver_number: int | None = None,
        is_pit_out_lap: bool | None = None,
    ) -> list[Lap]:
        """Consulta as voltas registradas em uma sessão."""
        params: dict[str, Any] = {"session_key": session_key}
        if driver_number is not None:
            params["driver_number"] = driver_number
        if is_pit_out_lap is not None:
            params["is_pit_out_lap"] = str(is_pit_out_lap).lower()

        raw_data = self._get("laps", params=params)
        return [Lap.model_validate(item) for item in raw_data]

    def get_session_results(
        self,
        session_key: int | str | None = None,
        meeting_key: int | None = None,
        min_meeting_key: int | None = None,
        max_meeting_key: int | None = None,
        position: int | None = None,
        allow_not_found: bool = True,
    ) -> list[SessionResult]:
        """Consulta classificações oficiais (/v1/session_result)."""
        params: dict[str, Any] = {}
        if session_key is not None:
            params["session_key"] = session_key
        if meeting_key is not None:
            params["meeting_key"] = meeting_key
        if position is not None:
            params["position"] = position

        raw_filters: list[str] = []
        if min_meeting_key is not None:
            raw_filters.append(f"meeting_key>={min_meeting_key}")
        if max_meeting_key is not None:
            raw_filters.append(f"meeting_key<={max_meeting_key}")

        raw_data = self._get(
            "session_result",
            params=params,
            raw_filters=raw_filters or None,
            allow_not_found=allow_not_found,
        )
        return [SessionResult.model_validate(item) for item in raw_data]

    def get_starting_grid(
        self,
        session_key: int | str | None = None,
        meeting_key: int | None = None,
    ) -> list[StartingGridEntry]:
        """Consulta o grid de largada oficial (/v1/starting_grid)."""
        params: dict[str, Any] = {}
        if session_key is not None:
            params["session_key"] = session_key
        if meeting_key is not None:
            params["meeting_key"] = meeting_key

        raw_data = self._get("starting_grid", params=params, allow_not_found=True)
        return [StartingGridEntry.model_validate(item) for item in raw_data]

    def get_pit_stops(self, session_key: int | str) -> list[PitStop]:
        """Consulta as paradas nos boxes de uma sessão (/v1/pit)."""
        raw_data = self._get(
            "pit", params={"session_key": session_key}, allow_not_found=True
        )
        return [PitStop.model_validate(item) for item in raw_data]

    def get_championship_drivers(
        self, session_key: int | str
    ) -> list[ChampionshipDriver]:
        """Consulta a classificação do campeonato (/v1/championship_drivers)."""
        raw_data = self._get(
            "championship_drivers",
            params={"session_key": session_key},
            allow_not_found=True,
        )
        return [ChampionshipDriver.model_validate(item) for item in raw_data]
