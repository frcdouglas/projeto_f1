"""Exceções personalizadas para a integração com a API OpenF1."""


class OpenF1BaseError(Exception):
    """Exceção base para erros relacionados à API OpenF1."""

    pass


class OpenF1ConnectionError(OpenF1BaseError):
    """Lançada quando ocorre falha de conexão, timeout ou DNS ao comunicar com a API."""

    pass


class OpenF1APIError(OpenF1BaseError):
    """Lançada quando a API retorna um código de status HTTP de erro (4xx, 5xx)."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"Erro na API OpenF1 [Status {status_code}]: {message}")


class ResourceNotFoundError(OpenF1BaseError):
    """Lançada quando uma consulta não retorna nenhum dado esperado."""

    pass
