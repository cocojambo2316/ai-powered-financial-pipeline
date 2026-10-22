"""
Main pipeline execution entrypoint (ELT - Ingestion Stage).
"""

import asyncio
import logging
import traceback

from src.extractors.stock_client import StockClient
from src.loaders.postgres_loader import PostgresLoader
from src.observability.ai_debugger import analyze_pipeline_failure

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("ELT_Runner")


async def run_pipeline():
    logger.info("=== Starting ELT Ingestion Job ===")

    # 1. Extract (Twelve Data demo key with AAPL)
    api_key = "demo"
    ticker = "AAPL"

    async with StockClient(api_key=api_key) as client:
        raw_data = await client.extract_data(ticker=ticker, interval="1day", outputsize=10)

    # 2. Load (Load to raw schema in PostgreSQL)
    loader = PostgresLoader()
    rows_loaded = loader.load_raw_stock_data(records=raw_data, table_name="stock_prices")

    logger.info(f"=== Pipeline completed successfully. Loaded rows: {rows_loaded} ===")


if __name__ == "__main__":
    try:
        asyncio.run(run_pipeline())
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        error_str = traceback.format_exc()
        analyze_pipeline_failure(error_str)
        raise e