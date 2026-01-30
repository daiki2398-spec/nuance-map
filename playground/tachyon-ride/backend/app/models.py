from sqlalchemy import Column, DateTime, Float, String, Integer, Text, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class OHLCV(Base):
    __tablename__ = "ohlcv"

    # Composite primary key usually needed for TimescaleDB, but for strict SQL alchemy we define it here.
    # Note: TimescaleDB handles time partitioning.
    time = Column(DateTime(timezone=True), primary_key=True, index=True)
    symbol = Column(String(20), primary_key=True, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    
    # Additional metadata if needed
    exchange = Column(String(50), nullable=True)

class Signal(Base):
    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    time = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    symbol = Column(String(20), index=True)
    pump_score = Column(Float)
    reason = Column(Text)  # JSON or text description of why
    risk_level = Column(String(20)) # e.g. "HIGH", "MEDIUM"
    meta_data = Column(Text) # JSON string for detailed metrics

class UserSettings(Base):
    __tablename__ = "user_settings"
    
    user_id = Column(String(50), primary_key=True, index=True) # e.g. device_id or username
    notification_enabled = Column(Integer, default=0) # 0=False, 1=True (SQLite bool issue safe)
    risk_tolerance = Column(String(20), default="medium") # low, medium, high
    fcm_token = Column(String(255), nullable=True)

