# PumpPulse MVP Walkthrough

## Overview
We have successfully implemented the Phase 0 MVP for PumpPulse. This includes:
- **Backend**: FastAPI with TimescaleDB (PostgreSQL) and Redis.
- **Logic**: Technical analysis using TA-Lib (RSI, Bollinger Bands, Volume Z-Score).
- **Collector**: Data ingestion service for Crypto markets (Binance/CCXT).
- **Frontend**: Next.js Dashboard to visualize PumpScores.

## Prerequisites
- Docker & Docker Compose
- (Optional) Python 3.11+ / Node.js 18+ for local debugging outside Docker.

## How to Run
1. **Build and Start Services**
   Run the following command in the project root:
   ```bash
   docker-compose up --build
   ```
   This will start:
   - `timescaledb` (Port 5432)
   - `redis` (Port 6379)
   - `backend` (Port 8000)
   - `frontend` (Port 3000)

2. **Verify Backend**
   - Health Check: `http://localhost:8000/health`
   - Test Analysis: `curl -X POST "http://localhost:8000/analyze?symbol=BTC/USDT"`

3. **Open Dashboard**
   - Navigate to **[http://localhost:3000](http://localhost:3000)** in your browser.
   - You should see the PumpPulse Dashboard with real-time scores for BTC, ETH, SOL, etc.


## Phase 1 Feature Verification (Meme & Safety)

### 1. DEX Data & Safety
The dashboard now includes Meme coins (e.g., PEPE tests).
- **Normal Display**: If safe, shows Score.
- **Safety Warning**: If a Honeypot or High Risk token is detected, the card turns red with a `SECURITY ALERT` banner.
- **Verification**: Check the card for `TEST_SCAM` (simulated address in `page.tsx`) to see the alert.


### 2. Notifications
- Toggle the "🔔 Off/On" button in the top right.
- Check Backend Logs: When an analysis runs (auto-refresh every 60s or manual), check the terminal running `docker-compose`.
  - You should see: `INFO:notification_service: Sending to demo_user...` if a pump or risk is detected.

## Phase 2 Feature Verification (Stocks & Backtest)

### 1. Stock Tracking
- The dashboard now shows **NVDA** and **TSLA**.
- These cards use `yfinance` to fetch real market data (delayed 1h or EOD depending on Yahoo source).
- Note: Stock market is closed on weekends; data will be from the last trading session.

### 2. Backtesting
- Click the **Flask Icon (Test)** on any card.
- A modal will open showing the simulation results for that asset over the last 30-60 days.
- Check the **Win Rate** and **Avg Return**.
  - *Note*: If data is insufficient (crypto), it might show 0 trades. Try BTC or ETH.

## Architecture Notes
- The **Backend** uses a custom Docker image to include `ta-lib` C libraries.
- The **Frontend** fetches data from the backend via client-side calls to `localhost:8000`.
- **Data Persistence**: OHLCV data is stored in TimescaleDB hypertables.
