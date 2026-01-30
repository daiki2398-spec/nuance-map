import asyncio
import logging
from app.db import engine, DATABASE_URL
from app.models import Base
from sqlalchemy import text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def init_models():
    async with engine.begin() as conn:
        # Create tables
        logger.info("Creating tables...")
        await conn.run_sync(Base.metadata.create_all)
        
        # Convert to Hypertables (TimescaleDB specific)
        # We need to execute raw SQL for this.
        # Ignore error if already a hypertable
        try:
            logger.info("Converting 'ohlcv' to hypertable...")
            await conn.execute(text("SELECT create_hypertable('ohlcv', 'time', if_not_exists => TRUE);"))
        except Exception as e:
            logger.warning(f"Could not convert to hypertable (might be standard Postgres or already done): {e}")

    logger.info("Database initialized.")

if __name__ == "__main__":
    asyncio.run(init_models())
