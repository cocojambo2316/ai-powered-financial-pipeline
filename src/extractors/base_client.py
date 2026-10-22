"""
Module: base_client.py
Description: Asynchronous base API client providing resilient HTTP connection pooling,
structured logging, and exponential backoff retry routines for ELT ingestion pipelines.
"""

from abc import ABC, abstractmethod
import logging
from typing import Any, Dict, Optional
import httpx
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

# Konfiguracja loggera
logger = logging.getLogger(__name__)


class APIClientError(Exception):
    """Bazowy wyjątek dla błędów klienta API."""
    pass


class BaseAPIClient(ABC):
    """
    Abstrakcyjna klasa bazowa
    """

    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        timeout: float = 30.0,
        max_connections: int = 10,
    ) -> None:
        self.base_url: str = base_url.rstrip("/")
        self.api_key: Optional[str] = api_key
        self.timeout: httpx.Timeout = httpx.Timeout(timeout)
        self.limits: httpx.Limits = httpx.Limits(
            max_connections=max_connections,
            max_keepalive_connections=5
        )
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self) -> "BaseAPIClient":
        """Otwiera sesję asynchroniczną."""
        headers = self._get_default_headers()
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=self.timeout,
            limits=self.limits,
        )
        logger.info(f"Initialized AsyncClient session for: {self.base_url}")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Bezpiecznie zamyka pulę połączeń przy wyjściu z kontekstu."""
        if self._client:
            await self._client.aclose()
            self._client = None
            logger.info(f"Closed AsyncClient session for: {self.base_url}")

    def _get_default_headers(self) -> Dict[str, str]:
        """Konfiguracja domyślnych nagłówków zapytań."""
        headers = {
            "Accept": "application/json",
            "User-Agent": "Market-ELT-Pipeline/1.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Niskopoziomowa metoda wykonująca zapytania HTTP
        """
        if not self._client:
            raise APIClientError(
                "Klient HTTP nie jest otwarty. Użyj menedżera kontekstu: 'async with ... as client:'"
            )

        clean_endpoint = endpoint.lstrip("/")
        
        response = await self._client.request(
            method=method,
            url=clean_endpoint,
            params=params,
            json=json_data,
        )

        # Wyrzuca błąd
        response.raise_for_status()
        return response.json()

    async def get(
        self, 
        endpoint: str, 
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Wrapper dla zapytań HTTP GET."""
        return await self._make_request("GET", endpoint, params=params)

    async def post(
        self, 
        endpoint: str, 
        json_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Wrapper dla zapytań HTTP POST."""
        return await self._make_request("POST", endpoint, json_data=json_data)

    @abstractmethod
    async def extract_data(self, **kwargs) -> Any:
        """
        Abstrakcyjna metoda ekstrakcji.
        """
        pass