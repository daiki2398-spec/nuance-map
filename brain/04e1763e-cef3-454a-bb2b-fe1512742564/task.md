# PumpPulse Development Tasks

## Phase 0: MVP (Core Infrastructure & Crypto)
- [x] **Task 0.1: Backend Setup** <!-- id: 0 -->
    - [x] Create FastAPI project structure
    - [x] Design TimescaleDB schema
    - [x] Configure Redis connection
    - [x] Set up Docker environment (docker-compose)
- [x] **Task 0.2: Collector Service** <!-- id: 1 -->
    - [x] Implement CCXT fetcher for Binance/Bybit
    - [x] Create data ingestion worker
    - [x] Store OHLCV data to TimescaleDB
- [x] **Task 0.3: Logic Engine** <!-- id: 2 -->
    - [x] Implement `FeatureBuilder` class (TA-Lib wrappers)
    - [x] Calculate RSI, Bollinger Bands, Volume Z-Score
    - [x] Implement `detect_breakout` logic
- [x] **Task 0.4: Scoring System** <!-- id: 3 -->
    - [x] Implement PumpScore v0.1 calculation
    - [x] Create API endpoints for signals
- [x] **Task 0.5: Frontend MVP** <!-- id: 4 -->
    - [x] Initialize Next.js project
    - [x] Implement Token List view
    - [x] Implement Score display and basic chart integration

## Phase 1: Meme Support & Safety (Risk Management)
- [x] **Task 1.1: DEX Data Integration** <!-- id: 5 -->
    - [x] Connect to GeckoTerminal API
- [x] **Task 1.2: Security Module** <!-- id: 6 -->
    - [x] Integrate GoPlus Security API
    - [x] Implement Honeypot/Rug Pull checks
- [x] **Task 1.3: Notification System** <!-- id: 7 -->
    - [x] Implement Push Notifications (FCM/OneSignal)
- [x] **Task 1.4: User Configuration** <!-- id: 8 -->
    - [x] User settings DB & API

## Phase 2: Refinement & Expansion (Stocks)
- [x] **Task 2.1: Stock API Integration** <!-- id: 9 -->
    - [x] Connect to yfinance API
- [x] **Task 2.2: Backtest Engine** <!-- id: 10 -->
    - [x] Implement historical simulation
- [x] **Task 2.3: App Polish & Dark Mode** <!-- id: 11 -->
    - [x] UI improvements & Backtest Modal
