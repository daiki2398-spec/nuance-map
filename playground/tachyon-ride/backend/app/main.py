from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to DB, Redis, etc.
    logger.info("PumpPulse Backend Starting up...")
    yield
    # Shutdown: Close connections
    logger.info("PumpPulse Backend Shutting down...")

app = FastAPI(
    title="PumpPulse API",
    version="1.0",
    description="Backend for PumpPulse - Crypto Anomaly Detection System",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "PumpPulse Backend"}

@app.get("/")
async def root():
    return {"message": "Welcome to PumpPulse API"}

@app.post("/analyze")
async def analyze_symbol(symbol: str, network: str = "eth", address: str = None, type: str = "CRYPTO"):
    """
    On-demand analysis.
    type: "CRYPTO" (CEX), "DEX", "STOCK"
    """
    from app.collector import MarketDataCollector
    from app.dex_collector import DexCollector
    from app.stock_collector import StockCollector
    from app.scoring import ScoringEngine
    from app.security import SecurityModule
    import pandas as pd
    
    ohlcv = []
    security_data = {}
    
    # 1. Fetch Data
    if type == "STOCK":
        collector = StockCollector()
        ohlcv = await collector.fetch_ohlcv(symbol)
    elif address or type == "DEX":
        # DEX Mode
        collector = DexCollector()
        ohlcv = await collector.fetch_ohlcv(network, address)
        
        # Security Check
        sec_mod = SecurityModule()
        chain_map = {"eth": "1", "bsc": "56", "base": "8453"}
        chain_id = chain_map.get(network, "1")
        security_data = await sec_mod.check_token_security(chain_id, address)
    else:
        # CEX Mode
        collector = MarketDataCollector()
        ohlcv = await collector.fetch_ohlcv(symbol)
        await collector.close()
    
    if not ohlcv:
        return {"error": "No data found"}
        
    # 2. Process
    df = pd.DataFrame(ohlcv, columns=['time', 'open', 'high', 'low', 'close', 'volume'])
    df['time'] = pd.to_datetime(df['time'], unit='ms')
    
    # 3. Score
    raw_result = ScoringEngine.calculate_score(df)
    
    # 4. Integrate Risk
    final_result = ScoringEngine.adjust_for_risk(raw_result['score'], raw_result['reasons'], security_data)
    
    # 5. Trigger Notification (Simulated)
    from app.notification import NotificationService
    demo_settings = {"notification_enabled": True} 
    await NotificationService.check_and_alert(demo_settings, final_result, symbol)
    
    return {
        "symbol": symbol,
        "type": type,
        "analysis": {
            "score": final_result['score'],
            "reasons": final_result['reasons'],
            "meta": raw_result['meta'],
            "security": security_data
        }
    }

@app.post("/backtest")
async def run_backtest(symbol: str, type: str = "CRYPTO"):
    """
    Run a simulation on historical data.
    """
    from app.stock_collector import StockCollector
    from app.collector import MarketDataCollector
    from app.backtest import Backtester
    import pandas as pd
    
    ohlcv = []
    # Simplified fetching for backtest (reuse collectors but request longer period usually)
    # Here we reuse the MVP fetchers which default to ~100 candles.
    # For meaningful backtest we might need more, but let's stick to what we have or extend.
    
    if type == "STOCK":
        collector = StockCollector()
        ohlcv = await collector.fetch_ohlcv(symbol, period='60d', interval='1h') # Longer period for stocks
    else:
        collector = MarketDataCollector()
        ohlcv = await collector.fetch_ohlcv(symbol, limit=500) # CEX limit
        await collector.close()
        
    if not ohlcv:
         return {"error": "No data for backtest"}

    df = pd.DataFrame(ohlcv, columns=['time', 'open', 'high', 'low', 'close', 'volume'])
    df['time'] = pd.to_datetime(df['time'], unit='ms')
    
    results = Backtester.run_simulation(df)
    return results

@app.post("/settings")
async def update_settings(user_id: str, enabled: bool):
    """
    Mock endpoint to save user settings.
    """
    # In real app: Upsert to UserSettings table
    logger.info(f"Settings updated for {user_id}: Notifications={'ON' if enabled else 'OFF'}")
    return {"status": "success", "user_id": user_id, "notification_enabled": enabled}
