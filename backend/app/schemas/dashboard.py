from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class MarketSnapshot(BaseModel):
    current_price: float = Field(description="Current market price")
    daily_change: float = Field(description="Absolute change in price")
    daily_change_pct: float = Field(description="Percentage change in price")
    volume: int = Field(description="Current trading volume")
    market_cap: Optional[str] = Field(None, description="Formatted market capitalization")
    high_52_week: Optional[float] = Field(None, description="52 week high")
    low_52_week: Optional[float] = Field(None, description="52 week low")

class KeyLevels(BaseModel):
    support_1: Optional[float] = Field(None, description="Primary support level")
    support_2: Optional[float] = Field(None, description="Secondary support level")
    resistance_1: Optional[float] = Field(None, description="Primary resistance level")
    resistance_2: Optional[float] = Field(None, description="Secondary resistance level")

class DataSourceInfo(BaseModel):
    source: str = Field(description="Data provider name")
    retrieved_at: str = Field(description="ISO timestamp of when the server fetched it")
    market_timestamp: str = Field(description="Timestamp of the actual market data")
    delayed_or_realtime: str = Field(description="'realtime' or 'delayed'")
    data_period: str = Field(description="e.g. '1D', '15m'")

class DashboardResponse(BaseModel):
    market_snapshot: MarketSnapshot
    price_action: Dict[str, Any] = Field(description="Price action analysis dictionary")
    technical_analysis: Dict[str, Any] = Field(description="Technical analysis summary dictionary")
    fundamental_analysis: Dict[str, Any] = Field(description="Fundamental analysis summary dictionary")
    risk_analysis: Dict[str, Any] = Field(description="Risk assessment dictionary")
    key_levels: KeyLevels
    market_context: Dict[str, Any] = Field(description="Broader market context dictionary")
    
    written_analysis: str = Field(description="A detailed markdown report covering all findings")
    dashboard: Dict[str, Any] = Field(description="Key metrics and fields for the frontend dashboard UI")
    
    data_sources: List[DataSourceInfo] = Field(description="Array of sources used for this analysis")
    data_freshness: str = Field(description="Human readable string describing data recency")
    confidence: int = Field(description="AI confidence score 0-100")
