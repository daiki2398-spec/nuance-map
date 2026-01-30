import httpx
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SecurityModule:
    # GoPlus API Public Endpoint
    BASE_URL = "https://api.gopluslabs.io/api/v1"

    async def check_token_security(self, chain_id: str, address: str):
        """
        Check token security using GoPlus API.
        chain_id: '1' (ETH), '56' (BSC), '137' (Polygon), '8453' (Base), '42161' (Arbitrum), '204' (opBNB), etc.
        For Solana, GoPlus has a specific endpoint, but we'll stick to EVM structure for MVP or adopt as needed.
        """
        url = f"{self.BASE_URL}/token_security/{chain_id}"
        params = {"contract_addresses": address}
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                result = data.get('result', {}).get(address.lower(), {})
                
                if not result:
                    # Retry with checksum address if needed, or return generic
                    return {"risk": "unknown", "details": "No data found"}
                
                is_honeypot = result.get('is_honeypot') == '1'
                sell_tax = float(result.get('sell_tax', 0) or 0) * 100
                buy_tax = float(result.get('buy_tax', 0) or 0) * 100
                cannot_sell_all = result.get('cannot_sell_all') == '1'
                owner_change_balance = result.get('owner_change_balance') == '1'
                
                is_high_risk = is_honeypot or cannot_sell_all or sell_tax > 30
                
                return {
                    "is_honeypot": is_honeypot,
                    "sell_tax": sell_tax,
                    "buy_tax": buy_tax,
                    "cannot_sell_all": cannot_sell_all,
                    "high_risk": is_high_risk,
                    "details": result
                }

            except Exception as e:
                logger.error(f"Error checking security: {e}")
                return {"risk": "error", "details": str(e)}
