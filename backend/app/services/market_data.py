import httpx
import asyncio
import datetime
from typing import List, Dict, Any, Optional
import random

from app.schemas.market import MarketDataRecord
from app.core.config import settings

class MarketDataService:
    def __init__(self):
        self.api_key = settings.MARKET_DATA_API_KEY
        
    async def get_quote(self, symbol: str) -> MarketDataRecord:
        """Fetch real-time or delayed quote for a symbol. Uses mock if no API key is provided."""
        if not self.api_key or self.api_key == "mock_key":
            return self._generate_mock_quote(symbol)
            
        # In a real scenario, this would call AlphaVantage, Finnhub, or similar
        return self._generate_mock_quote(symbol)
        
    async def get_history(self, symbol: str, days: int = 30) -> List[MarketDataRecord]:
        """Fetch historical OHLCV data."""
        if not self.api_key or self.api_key == "mock_key":
            return self._generate_mock_history(symbol, days)
            
        return self._generate_mock_history(symbol, days)
        
    async def get_indices(self) -> List[MarketDataRecord]:
        """Fetch market overview indices (NIFTY 50, SENSEX, etc.)"""
        indices = ["^NSEI", "^BSESN", "^NSEBANK"]
        tasks = [self.get_quote(sym) for sym in indices]
        return await asyncio.gather(*tasks)
        
    def calculate_sma(self, data: List[MarketDataRecord], period: int = 20) -> List[Dict[str, Any]]:
        """Calculate Simple Moving Average."""
        if len(data) < period:
            return []
            
        sma = []
        for i in range(len(data) - period + 1):
            window = data[i:i+period]
            avg = sum(d.close for d in window) / period
            sma.append({
                "time": window[-1].timestamp,
                "value": avg
            })
        return sma
        
    def calculate_rsi(self, data: List[MarketDataRecord], period: int = 14) -> List[Dict[str, Any]]:
        """Calculate Relative Strength Index."""
        if len(data) <= period:
            return []
            
        rsi_data = []
        gains = []
        losses = []
        
        for i in range(1, len(data)):
            change = data[i].close - data[i-1].close
            gains.append(max(change, 0))
            losses.append(abs(min(change, 0)))
            
        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period
        
        for i in range(period, len(data)):
            if avg_loss == 0:
                rs = 100
            else:
                rs = avg_gain / avg_loss
            
            rsi = 100 - (100 / (1 + rs))
            rsi_data.append({
                "time": data[i].timestamp,
                "value": rsi
            })
            
            if i < len(data) - 1:
                change = data[i+1].close - data[i].close
                gain = max(change, 0)
                loss = abs(min(change, 0))
                avg_gain = (avg_gain * (period - 1) + gain) / period
                avg_loss = (avg_loss * (period - 1) + loss) / period
                
        return rsi_data
        
    def _generate_mock_quote(self, symbol: str) -> MarketDataRecord:
        base_price = 2500.0 if "RELIANCE" in symbol else 150.0 if "AAPL" in symbol else 25000.0
        current_price = base_price * (1 + (random.random() - 0.5) * 0.05)
        
        return MarketDataRecord(
            symbol=symbol,
            exchange="NSE" if ".NS" in symbol or "^" in symbol else "NASDAQ",
            company_name=f"{symbol} Inc",
            timestamp=datetime.datetime.utcnow().isoformat(),
            open=current_price * 0.99,
            high=current_price * 1.02,
            low=current_price * 0.98,
            close=current_price,
            volume=random.randint(100000, 5000000),
            currency="INR" if ".NS" in symbol or "^" in symbol else "USD",
            data_source="MoneyMate Mock API (Compliant)",
            data_status="SUCCESS",
            is_delayed=True,
            retrieved_at=datetime.datetime.utcnow().isoformat()
        )
        
    def _generate_mock_history(self, symbol: str, days: int) -> List[MarketDataRecord]:
        history = []
        base_price = 2500.0 if "RELIANCE" in symbol else 150.0 if "AAPL" in symbol else 25000.0
        current_price = base_price
        
        now = datetime.datetime.utcnow()
        for i in range(days, 0, -1):
            date = now - datetime.timedelta(days=i)
            # Skip weekends
            if date.weekday() >= 5:
                continue
                
            change = (random.random() - 0.45) * 0.02
            current_price = current_price * (1 + change)
            
            history.append(MarketDataRecord(
                symbol=symbol,
                exchange="NSE" if ".NS" in symbol or "^" in symbol else "NASDAQ",
                company_name=f"{symbol} Inc",
                timestamp=date.strftime("%Y-%m-%d"),
                open=current_price * 0.99,
                high=current_price * 1.02,
                low=current_price * 0.98,
                close=current_price,
                volume=random.randint(100000, 5000000),
                currency="INR" if ".NS" in symbol or "^" in symbol else "USD",
                data_source="MoneyMate Mock API (Compliant)",
                data_status="SUCCESS",
                is_delayed=True,
                retrieved_at=datetime.datetime.utcnow().isoformat()
            ))
        return history

market_service = MarketDataService()
