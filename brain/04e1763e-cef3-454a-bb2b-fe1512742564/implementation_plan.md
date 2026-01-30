# Implementation Plan - Phase 2: Refinement & Expansion (Stocks)

# Goal Description
Expand PumpPulse to support US Stocks (using Alpha Vantage or Polygon.io mock) and implement a Backtesting Engine to verify the win rate of the PumpScore. We will also polish the UI (Dark Mode toggle, Charts).

## User Review Required
> [!IMPORTANT]
> - **Stock Data**: Using **Alpha Vantage** (Free Tier Limit: 25 req/day) or **Yahoo Finance (`yfinance`)** for more lenient limits. I will use `yfinance` for this MVP to avoid rate limits.
> - **Backtesting**: Will run on historical data stored in TimescaleDB.

## Proposed Changes

### Backend
#### [NEW] [backend/app/stock_collector.py](file:///C:/Users/daiki/.gemini/antigravity/playground/tachyon-ride/backend/app/stock_collector.py)
- Use `yfinance` library to fetch stock data (e.g., NVDA, TSLA).
- Normalize to `OHLCV` model.

#### [NEW] [backend/app/backtest.py](file:///C:/Users/daiki/.gemini/antigravity/playground/tachyon-ride/backend/app/backtest.py)
- `Backtester` class.
- Logic:
  1. Fetch past 30 days of 1h data.
  2. Run `ScoringEngine` on each candle.
  3. If Score > 60, simulate "Buy".
  4. Check price change after 24h.
  5. Return win rate and profit factor.

#### [MODIFY] [backend/app/main.py](file:///C:/Users/daiki/.gemini/antigravity/playground/tachyon-ride/backend/app/main.py)
- Update `/analyze` to support `type='STOCK'`.
- New endpoint `/backtest` to run simulation.

### Frontend
#### [MODIFY] [frontend/app/page.tsx](file:///C:/Users/daiki/.gemini/antigravity/playground/tachyon-ride/frontend/app/page.tsx)
- **Fix**: Re-implement the Notification Toggle (previous attempt failed).
- **New Feature**: Add "Stocks" section to the grid.
- **New Feature**: "Run Backtest" button and results modal.

## Verification Plan
### Automated Tests
- `yfinance` fetcher test (console print).
- Backtest logic test on static known data.

### Manual Verification
- Click "Run Backtest" -> See Win Rate > 50% (hopefully).
- Toggle Notifications -> Verify log output.
