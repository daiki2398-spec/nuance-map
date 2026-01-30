from app.scoring import ScoringEngine
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Backtester:
    @staticmethod
    def run_simulation(df: pd.DataFrame, threshold=60, profit_target=0.05, stop_loss=0.03):
        """
        Simulate trading based on PumpScore.
        Rules:
        - Buy if Score >= threshold
        - Sell if price >= entry * (1 + profit_target) OR price <= entry * (1 - stop_loss)
        - Or Sell after 24h (approx 24 candles if 1h)
        """
        if df.empty:
            return {"error": "Empty data"}
        
        # Calculate scores for all historical data
        # Note: This is computationally expensive iterate. Optimized way is vectorization using indicators directly.
        # For MVP, we iterate.
        
        trades = []
        in_position = False
        entry_price = 0
        entry_index = 0
        
        # We need at least 20 candles for indicators
        for i in range(30, len(df)):
            current_candle = df.iloc[i]
            
            # Check exit conditions if in position
            if in_position:
                price = current_candle['close']
                pnl_pct = (price - entry_price) / entry_price
                
                # Check Time Exit (24 bars)
                time_held = i - entry_index
                
                if pnl_pct >= profit_target:
                    trades.append({"result": "WIN", "pnl": pnl_pct, "bars": time_held})
                    in_position = False
                elif pnl_pct <= -stop_loss:
                    trades.append({"result": "LOSS", "pnl": pnl_pct, "bars": time_held})
                    in_position = False
                elif time_held >= 24:
                    trades.append({"result": "TIMEOUT", "pnl": pnl_pct, "bars": time_held})
                    in_position = False
                continue
            
            # Check Entry Condition
            # Slice historical data up to i (exclusive of future)
            # We include 'i' as the 'latest' candle to score
            window = df.iloc[max(0, i-50):i+1].copy()
            score_result = ScoringEngine.calculate_score(window)
            
            if score_result['score'] >= threshold:
                in_position = True
                entry_price = current_candle['close']
                entry_index = i
                
        # Calculate Stats
        total_trades = len(trades)
        if total_trades == 0:
             return {"trades": 0, "win_rate": 0, "equity_curve": []}
             
        wins = len([t for t in trades if t['pnl'] > 0])
        win_rate = (wins / total_trades) * 100
        avg_return = sum([t['pnl'] for t in trades]) / total_trades
        
        return {
            "total_trades": total_trades,
            "win_rate": round(win_rate, 2),
            "avg_return": round(avg_return * 100, 2),
            "trades": trades[-5:] # Return last 5 details
        }
