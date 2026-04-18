import re
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from .config import ALLOWED_HISTORY_INTERVALS, DEFAULT_HISTORY_LIMIT, MT5_ENABLED
from .schemas import (
    RiskRequest,
    RiskResponse,
    QuoteResponse,
    HistoryResponse,
    SignalResponse,
    IndicatorHistoryResponse,
)
from .services.market_data import fetch_quote, fetch_history
from .services.indicators import (
    build_indicator_overview,
    build_indicator_history,
    generate_trade_signal,
)
from .services.risk import calculate_risk_management
from .services.mt5_integration import get_mt5_account_info, get_mt5_symbols, get_mt5_positions

SYMBOL_REGEX = re.compile(r'^[A-Z0-9]{2,8}/[A-Z0-9]{2,8}$')


def clean_symbol(symbol: str) -> str:
    return symbol.strip().upper().replace('-', '/').replace(' ', '')


def validate_symbol(symbol: str) -> str:
    symbol = clean_symbol(symbol)
    if not SYMBOL_REGEX.match(symbol):
        raise HTTPException(
            status_code=422,
            detail='Symbol must use the format BASE/QUOTE with alphanumeric currency codes, e.g. BTC/USDT or EUR/USD.',
        )
    return symbol


def validate_interval(interval: str) -> str:
    if interval not in ALLOWED_HISTORY_INTERVALS:
        raise HTTPException(
            status_code=422,
            detail=f'Interval must be one of: {", ".join(ALLOWED_HISTORY_INTERVALS)}',
        )
    return interval

app = FastAPI(
    title="TradeMind AI",
    description="Decision-support tools for traders with market data, technical analysis, and risk calculations.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/market/quote", response_model=QuoteResponse)
def market_quote(symbol: str = Query(..., description="Symbol to query, e.g. BTC/USDT or EUR/USD")):
    symbol = validate_symbol(symbol)
    quote = fetch_quote(symbol)
    if quote is None:
        raise HTTPException(status_code=404, detail="Quote data not available")
    return quote

@app.get("/api/market/history", response_model=HistoryResponse)
def market_history(
    symbol: str = Query(..., description="Symbol to query, e.g. BTC/USDT or EUR/USD"),
    interval: str = Query("1d", description="Interval for historical bars"),
    limit: int = Query(DEFAULT_HISTORY_LIMIT, ge=10, le=500, description="Number of data points"),
):
    symbol = validate_symbol(symbol)
    interval = validate_interval(interval)
    history = fetch_history(symbol, interval=interval, limit=limit)
    if not history:
        raise HTTPException(status_code=404, detail="Historical data not available")
    return HistoryResponse(symbol=symbol, interval=interval, bars=history)

@app.get("/api/analysis/indicators", response_model=IndicatorHistoryResponse)
def analysis_indicators(
    symbol: str = Query(..., description="Symbol to analyze"),
    interval: str = Query("1d", description="Interval for historical bars"),
    limit: int = Query(DEFAULT_HISTORY_LIMIT, ge=10, le=500, description="Number of data points"),
):
    symbol = validate_symbol(symbol)
    interval = validate_interval(interval)
    history = fetch_history(symbol, interval=interval, limit=limit)
    if not history:
        raise HTTPException(status_code=404, detail="Unable to load market history")
    indicator_data = build_indicator_history(history)
    return IndicatorHistoryResponse(
        symbol=symbol,
        interval=interval,
        indicators=indicator_data["latest"],
        series=indicator_data["series"],
    )

@app.get("/api/analysis/signal", response_model=SignalResponse)
def analysis_signal(symbol: str = Query(..., description="Symbol to analyze")):
    symbol = validate_symbol(symbol)
    history = fetch_history(symbol, interval="1d", limit=DEFAULT_HISTORY_LIMIT)
    if not history:
        raise HTTPException(status_code=404, detail="Unable to load market history")
    indicators = build_indicator_overview(history)
    trade_suggestion = generate_trade_signal(indicators)
    return SignalResponse(symbol=symbol, indicators=indicators, suggestion=trade_suggestion)

@app.post("/api/risk/calc", response_model=RiskResponse)
def risk_calculator(request: RiskRequest):
    return calculate_risk_management(request)

def require_mt5_enabled():
    if not MT5_ENABLED:
        raise HTTPException(
            status_code=503,
            detail="MetaTrader5 integration is disabled. Enable MT5_ENABLED in the backend environment configuration to use this feature.",
        )

@app.get("/api/mt5/account")
def mt5_account():
    require_mt5_enabled()
    return get_mt5_account_info()

@app.get("/api/mt5/symbols")
def mt5_symbols():
    require_mt5_enabled()
    return get_mt5_symbols()

@app.get("/api/mt5/positions")
def mt5_positions():
    require_mt5_enabled()
    return get_mt5_positions()
