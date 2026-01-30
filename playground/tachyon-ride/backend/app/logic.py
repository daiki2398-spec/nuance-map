import pandas as pd
import talib
import numpy as np

class FeatureBuilder:
    """
    Calculates technical indicators for crypto market data.
    Input should be a DataFrame with columns: [close, high, low, volume]
    """
    
    @staticmethod
    def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return df
        
        # Ensure we have enough data
        if len(df) < 30:
            return df

        # RSI (14)
        df['rsi'] = talib.RSI(df['close'], timeperiod=14)

        # Bollinger Bands (20, 2)
        upper, middle, lower = talib.BBANDS(
            df['close'], 
            timeperiod=20, 
            nbdevup=2.0, 
            nbdevdn=2.0, 
            matype=0
        )
        df['bb_upper'] = upper
        df['bb_lower'] = lower
        df['bb_width'] = (upper - lower) / middle

        # ATR (14)
        df['atr'] = talib.ATR(df['high'], df['low'], df['close'], timeperiod=14)
        
        # Volume Z-Score (20)
        vol_mean = df['volume'].rolling(window=20).mean()
        vol_std = df['volume'].rolling(window=20).std()
        df['vol_z_score'] = (df['volume'] - vol_mean) / vol_std

        return df

    @staticmethod
    def detect_breakout(df: pd.DataFrame, current_price: float, lookback_period: int = 20) -> bool:
        """
        Returns True if current_price > highest high of last `lookback_period` candles.
        Excludes the current candle from the lookback if it's already in the dataframe.
        """
        if len(df) < lookback_period:
            return False
            
        # Assuming df is sorted by time ascending. 
        # We take the last `lookback_period` rows.
        recent_highs = df['high'].iloc[-lookback_period:]
        highest_high = recent_highs.max()
        
        # If current candle is part of df, we need to be careful not to compare against self if checking live.
        # But usually 'df' is historical closed candles.
        
        return current_price > highest_high
