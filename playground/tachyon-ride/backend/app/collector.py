import ccxt.async_support as ccxt
import asyncio
import logging
from datetime import datetime, timezone
import pandas as pd
from app.db import AsyncSessionLocal
from app.models import OHLCV
from sqlalchemy.dialects.postgresql import insert

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MarketDataCollector:
    def __init__(self, exchange_id='binance', symbols=['BTC/USDT']):
        self.exchange_id = exchange_id
        self.symbols = symbols
        self.exchange = getattr(ccxt, exchange_id)()
    
    async def fetch_ohlcv(self, symbol, timeframe='1m', limit=100):
        try:
            ohlcv = await self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            return ohlcv
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {e}")
            return []

    async def save_to_db(self, symbol, ohlcv_data):
        if not ohlcv_data:
            return

        async with AsyncSessionLocal() as session:
            stmt = insert(OHLCV).values([
                {
                    'time': datetime.fromtimestamp(entry[0] / 1000, tz=timezone.utc),
                    'symbol': symbol,
                    'open': entry[1],
                    'high': entry[2],
                    'low': entry[3],
                    'close': entry[4],
                    'volume': entry[5],
                    'exchange': self.exchange_id
                }
                for entry in ohlcv_data
            ])
            # Upsert logic: do nothing on conflict (or update if needed)
            stmt = stmt.on_conflict_do_update(
                index_elements=['time', 'symbol'],
                set_={
                    'open': stmt.excluded.open,
                    'high': stmt.excluded.high,
                    'low': stmt.excluded.low,
                    'close': stmt.excluded.close,
                    'volume': stmt.excluded.volume
                }
            )
            
            await session.execute(stmt)
            await session.commit()
            logger.info(f"Saved {len(ohlcv_data)} candles for {symbol}")

    async def run_loop(self, interval=60):
        logger.info(f"Starting collector for {self.exchange_id} - {self.symbols}")
        while True:
            for symbol in self.symbols:
                data = await self.fetch_ohlcv(symbol)
                await self.save_to_db(symbol, data)
            await asyncio.sleep(interval)

    async def close(self):
        await self.exchange.close()

async def start_collector():
    collector = MarketDataCollector(symbols=['BTC/USDT', 'ETH/USDT', 'SOL/USDT'])
    try:
        await collector.run_loop()
    finally:
        await collector.close()

if __name__ == "__main__":
    asyncio.run(start_collector())
