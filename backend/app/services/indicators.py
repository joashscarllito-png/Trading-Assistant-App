import pandas as pd
from typing import Dict, List


def series_from_history(history: List[dict]) -> pd.Series:
    closes = [bar["close"] for bar in history]
    return pd.Series(closes)


def ema(series: pd.Series, period: int) -> List[float]:
    return series.ewm(span=period, adjust=False).mean().tolist()


def rsi(series: pd.Series, period: int = 14) -> List[float]:
    delta = series.diff()
    gain = delta.clip(lower=0).fillna(0)
    loss = -delta.clip(upper=0).fillna(0)
    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, 1e-9)
    return (100 - (100 / (1 + rs))).fillna(50).tolist()


def macd(series: pd.Series, fast: int = 12, slow: int = 26, signal_period: int = 9) -> Dict[str, List[float]]:
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()
    histogram = macd_line - signal_line
    return {
        "macd_line": macd_line.tolist(),
        "signal_line": signal_line.tolist(),
        "histogram": histogram.tolist(),
    }


def build_indicator_overview(history: List[dict]) -> Dict:
    history_data = build_indicator_history(history)
    return history_data["latest"]


def build_indicator_history(history: List[dict]) -> Dict:
    series = series_from_history(history)
    ema_short = ema(series, 9)
    ema_long = ema(series, 21)
    rsi_values = rsi(series)
    macd_values = macd(series)
    items = []
    for idx, row in enumerate(history):
        items.append(
            {
                "time": row["time"],
                "close": float(row["close"]),
                "ema_short": float(ema_short[idx]),
                "ema_long": float(ema_long[idx]),
                "rsi": float(rsi_values[idx]),
                "macd_histogram": float(macd_values["histogram"][idx]),
            }
        )
    return {
        "latest": {
            "ema_short": float(ema_short[-1]),
            "ema_long": float(ema_long[-1]),
            "ema_short_trend": "up" if ema_short[-1] > ema_short[-2] else "down",
            "ema_long_trend": "up" if ema_long[-1] > ema_long[-2] else "down",
            "rsi": float(rsi_values[-1]),
            "macd_histogram": float(macd_values["histogram"][-1]),
            "recent_close": float(series.iloc[-1]),
        },
        "series": items,
    }


def generate_trade_signal(indicators: Dict) -> Dict:
    rsi = indicators.get("rsi", 50)
    ema_short = indicators.get("ema_short")
    ema_long = indicators.get("ema_long")
    macd_hist = indicators.get("macd_histogram", 0)
    suggestion = "neutral"
    reasons = []

    if ema_short is not None and ema_long is not None:
        if ema_short > ema_long and macd_hist > 0:
            suggestion = "bullish"
            reasons.append("Short EMA above long EMA and MACD histogram positive")
        elif ema_short < ema_long and macd_hist < 0:
            suggestion = "bearish"
            reasons.append("Short EMA below long EMA and MACD histogram negative")

    if rsi > 70:
        reasons.append("RSI is overbought")
    elif rsi < 30:
        reasons.append("RSI is oversold")

    if suggestion == "neutral" and reasons:
        if rsi < 30 and macd_hist > 0:
            suggestion = "bullish"
            reasons.append("Momentum is turning bullish from oversold condition")
        elif rsi > 70 and macd_hist < 0:
            suggestion = "bearish"
            reasons.append("Momentum is weakening from overbought condition")

    return {
        "recommendation": suggestion,
        "reasons": reasons or ["Indicators are mixed, use caution"],
    }
