import yfinance as yf
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StockCollector:
    async def fetch_ohlcv(self, symbol: str, interval='1h', period='1mo'):
        """
        Fetch OHLCV data from Yahoo Finance.
        symbol: e.g. "NVDA", "TSLA"
        """
        try:
            # yfinance fetch is synchronous, but fast enough for MVP. 
            # In prod, run in executor.
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"No data for {symbol}")
                return []
                
            # Normalize to list of [time_ms, open, high, low, close, volume]
            formatted_data = []
            for index, row in df.iterrows():
                # index is Timestamp
                time_ms = int(index.timestamp() * 1000)
                formatted_data.append([
                    time_ms,
                    float(row['Open']),
                    float(row['High']),
                    float(row['Low']),
                    float(row['Close']),
                    float(row['Volume'])
                ])
                
            return formatted_data
            
        except Exception as e:
            logger.error(f"Error fetching stock {symbol}: {e}")
            return []
