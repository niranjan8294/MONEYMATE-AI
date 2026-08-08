from pydantic import BaseModel, Field
from typing import Optional

class MarketDataRecord(BaseModel):
    symbol: str = Field(description="Ticker symbol, e.g., RELIANCE.NS")
    exchange: str = Field(description="Exchange name, e.g., NSE")
    company_name: str = Field(description="Full name of the company")
    timestamp: str = Field(description="ISO string timestamp of the data")
    
    open: float = Field(description="Opening price")
    high: float = Field(description="Highest price")
    low: float = Field(description="Lowest price")
    close: float = Field(description="Closing price (or current price if real-time)")
    volume: int = Field(description="Trading volume")
    
    currency: str = Field(default="INR", description="Currency code")
    data_source: str = Field(description="The source API/provider name")
    data_status: str = Field(description="Status: SUCCESS, STALE, etc.")
    is_delayed: bool = Field(description="True if the data is delayed (e.g. 15 mins)")
    retrieved_at: str = Field(description="ISO string of when the server fetched it")

class TechnicalIndicatorParams(BaseModel):
    sma_period: int = Field(default=20)
    rsi_period: int = Field(default=14)
    macd_fast: int = Field(default=12)
    macd_slow: int = Field(default=26)
    macd_signal: int = Field(default=9)
