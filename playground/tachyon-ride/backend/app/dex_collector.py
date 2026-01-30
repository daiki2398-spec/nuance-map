import httpx
import logging
import pandas as pd
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DexCollector:
    BASE_URL = "https://api.geckoterminal.com/api/v2"

    async def fetch_ohlcv(self, network: str, pool_address: str, timeframe='minute', aggregate=1, limit=100):
        """
        Fetch OHLCV data from GeckoTerminal.
        Endpoint: /networks/{network}/pools/{pool_address}/ohlcv/{timeframe}
        """
        url = f"{self.BASE_URL}/networks/{network}/pools/{pool_address}/ohlcv/{timeframe}"
        params = {
            'aggregate': aggregate,
            'limit': limit,
            'currency': 'usd', 
            'token': 'base' 
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                # GeckoTerminal returns:
                # "data": { "attributes": { "ohlcv_list": [ [time, open, high, low, close, vol], ... ] } }
                ohlcv_list = data.get('data', {}).get('attributes', {}).get('ohlcv_list', [])
                
                # Convert to standard format [time_ms, open, high, low, close, vol]
                # Gecko time is unix timestamp (seconds)
                formatted_data = []
                for entry in ohlcv_list:
                   formatted_data.append([
                       entry[0] * 1000, # ms
                       float(entry[1]),
                       float(entry[2]),
                       float(entry[3]),
                       float(entry[4]),
                       float(entry[5])
                   ])
                
                # Sort by time ascending
                formatted_data.sort(key=lambda x: x[0])
                
                return formatted_data
                
            except Exception as e:
                logger.error(f"Error fetching DEX data: {e}")
                return []
