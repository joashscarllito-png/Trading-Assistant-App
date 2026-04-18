from typing import List, Optional
from pydantic import BaseModel, Field


class QuoteResponse(BaseModel):
    symbol: str
    price: float
    timestamp: str
    source: str


class BarData(BaseModel):
    time: int
    open: float
    high: float
    low: float
    close: float
    volume: float


class HistoryResponse(BaseModel):
    symbol: str
    interval: str
    bars: List[BarData]


class IndicatorSeriesItem(BaseModel):
    time: int
    close: float
    ema_short: float
    ema_long: float
    rsi: float
    macd_histogram: float


class IndicatorSummary(BaseModel):
    ema_short: float
    ema_long: float
    ema_short_trend: str
    ema_long_trend: str
    rsi: float
    macd_histogram: float
    recent_close: float


class IndicatorHistoryResponse(BaseModel):
    symbol: str
    interval: str
    indicators: IndicatorSummary
    series: List[IndicatorSeriesItem]


class SignalResponse(BaseModel):
    symbol: str
    indicators: dict
    suggestion: dict


class RiskRequest(BaseModel):
    account_balance: float = Field(..., gt=0)
    risk_percent: float = Field(..., ge=0.1, le=10)
    entry_price: float = Field(..., gt=0)
    stop_loss: float = Field(..., gt=0)
    take_profit: float = Field(..., gt=0)
    asset_type: str = Field("crypto", description="Asset type: forex or crypto")


class RiskResponse(BaseModel):
    account_balance: float
    risk_percent: float
    risk_amount: float
    entry_price: float
    stop_loss: float
    take_profit: float
    position_size: float
    expected_loss: float
    expected_profit: float
    risk_reward_ratio: float
    notes: Optional[str] = None
