"""
Module: postgres_loader.py
Description: Ingests raw extracted market data into PostgreSQL (Raw Staging Layer).
"""

import logging
from typing import Any, Dict, List
from sqlalchemy import create_engine, text
import pandas as pd

logger = logging.getLogger(__name__)


class PostgresLoader:
    """
    Loader for ingesting raw stock market data into PostgreSQL.
    """

    def __init__(self, db_url: str = "postgresql://elt_user:elt_password@localhost:5432/financial_db") -> None:
        self.engine = create_engine(db_url)

    def init_raw_schema(self) -> None:
        """Creates an isolated 'raw' schema in the database if it doesn't already exist."""
        with self.engine.connect() as conn:
            conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw;"))
            conn.commit()
            logger.info("Schema 'raw' verified/created.")

    def load_raw_stock_data(self, records: List[Dict[str, Any]], table_name: str = "stock_prices") -> int:
        """
        Loads raw dictionaries into the raw.stock_prices table.
        """
        if not records:
            logger.warning("No records to load.")
            return 0

        self.init_raw_schema()

        # Convert list of dictionaries to DataFrame for bulk insert
        df = pd.DataFrame(records)

        # Save to PostgreSQL in schema 'raw'
        df.to_sql(
            name=table_name,
            con=self.engine,
            schema="raw",
            if_exists="append",  # Append to existing table if it exists
            index=False,
        )

        logger.info(f"Loaded {len(df)} records into raw.{table_name}")
        return len(df)