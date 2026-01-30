from app.logic import FeatureBuilder
import pandas as pd

class ScoringEngine:
    @staticmethod
    def calculate_score(df: pd.DataFrame) -> dict:
        """
        Calculates PumpScore (0-100) based on the latest candle in the DataFrame.
        """
        if df.empty or len(df) < 20:
            return {"score": 0, "reasons": []}
            
        # Ensure indicators are present
        if 'rsi' not in df.columns:
            df = FeatureBuilder.add_indicators(df)
            
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        score = 0
        reasons = []
        
        # 1. Volume Logic (Weight: High)
        if latest.get('vol_z_score', 0) > 3.0:
            score += 40
            reasons.append("Volume Explosion (Z-Score > 3.0)")
        elif latest.get('vol_z_score', 0) > 2.0:
            score += 25
            reasons.append("High Volume (Z-Score > 2.0)")
            
        # 2. RSI Logic (Reversal or Momentum)
        rsi = latest.get('rsi', 50)
        if rsi < 30:
            score += 10
            reasons.append("Oversold (RSI < 30)")
        elif rsi > 70:
            # Momentum context needed, but for MVP we might flag it
            pass 
            
        # 3. Volatility Compression
        bb_width = latest.get('bb_width', 1.0)
        # Using a hardcoded threshold for MVP, ideal would be percentile
        if bb_width < 0.05: # Very tight brands
            score += 20
            reasons.append("Volatility Compression (squeeze)")
            
        # 4. Breakout Check
        if FeatureBuilder.detect_breakout(df.iloc[:-1], latest['close']):
            score += 30
            reasons.append("Price Breakout (New High)")

        # 5. Security / Risk Check (Override)
        # Assuming 'security' is passed in meta or managed outside. 
        # For this design, let's accept security_data argument or look for it in df metadata if we were storing it.
        # But `calculate_score` signature here only takes df.
        # We will wrap it or handle it in the caller. 
        # Let's add a `security_data` optional arg.
        
        return {
            "score": total_score,
            "reasons": reasons,
            "meta": {
                "rsi": rsi,
                "vol_z": latest.get('vol_z_score', 0),
                "close": latest['close']
            }
        }

    @staticmethod
    def adjust_for_risk(base_score: int, reasons: list, security_data: dict) -> dict:
        """
        Adjusts the score based on security data.
        """
        if not security_data:
            return {"score": base_score, "reasons": reasons}
            
        final_score = base_score
        
        if security_data.get('is_honeypot'):
            final_score = 0
            reasons.insert(0, "🚨 HONEYPOT DETECTED")
        
        if security_data.get('high_risk'):
            final_score = 0
            reasons.insert(0, "🚨 HIGH RISK CONTRACT")
            
        if security_data.get('sell_tax', 0) > 10:
             reasons.append(f"High Sell Tax: {security_data['sell_tax']}%")
             final_score = max(0, final_score - 20)
             
        return {"score": final_score, "reasons": reasons}
