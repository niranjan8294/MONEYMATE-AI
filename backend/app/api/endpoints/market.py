from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any

from app.schemas.market import MarketDataRecord
from app.services.market_data import market_service

router = APIRouter()

@router.get("/quote/{symbol}", response_model=MarketDataRecord)
async def get_quote(symbol: str):
    """Get the current or delayed quote for a specific symbol."""
    try:
        return await market_service.get_quote(symbol)
    except Exception as e:
        raise HTTPException(status_code=503, detail={
            "success": False,
            "error_code": "MARKET_DATA_UNAVAILABLE",
            "message": "Market data is temporarily unavailable.",
            "retryable": True
        })

@router.get("/history/{symbol}", response_model=List[MarketDataRecord])
async def get_history(symbol: str, days: int = 30):
    """Get historical OHLCV data for a specific symbol."""
    try:
        return await market_service.get_history(symbol, days)
    except Exception as e:
        raise HTTPException(status_code=503, detail={
            "success": False,
            "error_code": "MARKET_DATA_UNAVAILABLE",
            "message": "Market data is temporarily unavailable.",
            "retryable": True
        })

@router.get("/indices", response_model=List[MarketDataRecord])
async def get_indices():
    """Get quotes for major market indices."""
    try:
        return await market_service.get_indices()
    except Exception as e:
        raise HTTPException(status_code=503, detail={
            "success": False,
            "error_code": "MARKET_DATA_UNAVAILABLE",
            "message": "Market data is temporarily unavailable.",
            "retryable": True
        })

@router.get("/technicals/{symbol}")
async def get_technicals(symbol: str, days: int = 60):
    """Calculate and return technical indicators for a symbol."""
    try:
        history = await market_service.get_history(symbol, days)
        sma = market_service.calculate_sma(history, 20)
        rsi = market_service.calculate_rsi(history, 14)
        
        return {
            "symbol": symbol,
            "sma_20": sma,
            "rsi_14": rsi
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail={
            "success": False,
            "error_code": "MARKET_DATA_UNAVAILABLE",
            "message": "Market data is temporarily unavailable.",
            "retryable": True
        })

@router.get("/health")
async def health_check():
    return {"status": "healthy", "provider": "MoneyMate Compliant API"}
