"""
Module: stock_client.py
Description: Stock market data extractor inheriting from BaseAPIClient (Twelve Data API).
"""

import logging
from typing import Any, Dict, List, Optional
from src.extractors.base_client import BaseAPIClient, APIClientError

logger = logging.getLogger(__name__)


class StockClient(BaseAPIClient):
    """
    Client for extracting stock market data from Twelve Data API.
    """

    def __init__(
        self,
        base_url: str = "https://api.twelvedata.com",
        api_key: Optional[str] = "demo",
        timeout: float = 30.0,
    ) -> None:
        super().__init__(base_url=base_url, api_key=api_key, timeout=timeout)

    async def extract_data(
        self,
        ticker: str = "AAPL",
        interval: str = "1day",
        outputsize: int = 10,
        endpoint: str = "time_series",
        params: Optional[Dict[str, Any]] = None,
        **kwargs: Any,
    ) -> List[Dict[str, Any]]:
        """
        Gets OHLCV candle data for a given stock ticker from Twelve Data API.
        """
        request_params: Dict[str, Any] = params.copy() if params else {}
        request_params.update(kwargs)

        request_params["symbol"] = ticker
        request_params["interval"] = interval
        request_params["outputsize"] = outputsize
        request_params["apikey"] = self.api_key or "demo"

        logger.info(
            f"Extracting stock data for ticker='{ticker}', interval='{interval}', outputsize={outputsize}"
        )

        raw_response = await self.get(endpoint=endpoint, params=request_params)

        if raw_response.get("status") == "error":
            error_msg = raw_response.get("message", "Unknown API error from Twelve Data")
            logger.error(f"API returned logical error: {error_msg}")
            raise APIClientError(f"Twelve Data API Error: {error_msg}")

        values = raw_response.get("values", [])
        if not values:
            logger.warning(f"No candle records returned for {ticker}")
            return []

        # Add the ticker symbol to each record for context
        enriched_records: List[Dict[str, Any]] = []
        for row in values:
            record = dict(row)
            record["symbol"] = ticker
            enriched_records.append(record)

        logger.info(f"Successfully extracted {len(enriched_records)} candles for {ticker}")
        return enriched_records