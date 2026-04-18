import os
import requests
from typing import List, Optional
from datetime import datetime

BINANCE_BASE = "https://api.binance.com"
FOREX_BASE = "https://api.exchangerate.host"

FIAT_CURRENCIES = {
    "USD",
    "EUR",
    "GBP",
    "JPY",
    "CHF",
    "AUD",
    "CAD",
    "NZD",
    "CNY",
    "HKD",
    "SGD",
    "SEK",
    "NOK",
    "DKK",
    "ZAR",
    "INR",
    "BRL",
    "RUB",
    "MXN",
    "TRY",
    "KRW",
    "PLN",
    "CZK",
    "HUF",
    "ILS",
    "AED",
    "SAR",
    "MYR",
    "THB",
    "IDR",
    "PHP",
    "VND",
}


def normalize_symbol(symbol: str) -> str:
    return symbol.strip().upper().replace("-", "/")


def is_forex_symbol(symbol: str) -> bool:
    if "/" not in symbol or symbol.count("/") != 1:
        return False
    base, quote = symbol.split("/")
    return base in FIAT_CURRENCIES and quote in FIAT_CURRENCIES


def fetch_quote(symbol: str) -> Optional[dict]:
    symbol = normalize_symbol(symbol)
    if is_forex_symbol(symbol):
        base, quote = symbol.split("/")
        resp = requests.get(f"{FOREX_BASE}/latest", params={"base": base, "symbols": quote})
        if resp.ok:
            data = resp.json()
            rate = data.get("rates", {}).get(quote)
            return {
                "symbol": symbol,
                "price": rate,
                "timestamp": data.get("date"),
                "source": "exchangerate.host",
            }
        return None

    binance_symbol = symbol.replace("/", "")
    resp = requests.get(f"{BINANCE_BASE}/api/v3/ticker/price", params={"symbol": binance_symbol})
    if resp.ok:
        data = resp.json()
        return {
            "symbol": symbol,
            "price": float(data["price"]),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "source": "binance",
        }
    return None


def format_ohlc_row(row):
    return {
        "time": int(row[0] // 1000),
        "open": float(row[1]),
        "high": float(row[2]),
        "low": float(row[3]),
        "close": float(row[4]),
        "volume": float(row[5]),
    }


def fetch_history(symbol: str, interval: str = "1d", limit: int = 100) -> List[dict]:
    symbol = normalize_symbol(symbol)
    if is_forex_symbol(symbol):
        base, quote = symbol.split("/")
        end_date = datetime.utcnow().date()
        start_date = end_date.fromordinal(end_date.toordinal() - max(limit, 30))
        resp = requests.get(
            f"{FOREX_BASE}/timeseries",
            params={
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "base": base,
                "symbols": quote,
            },
        )
        if resp.ok:
            data = resp.json()
            rates = data.get("rates", {})
            bars = []
            for when in sorted(rates.keys()):
                price = rates[when].get(quote)
                if price is None:
                    continue
                bars.append({"time": int(datetime.fromisoformat(when).timestamp()), "open": price, "high": price, "low": price, "close": price, "volume": 0})
            return bars[-limit:]
        return []

    binance_symbol = symbol.replace("/", "")
    resp = requests.get(
        f"{BINANCE_BASE}/api/v3/klines",
        params={"symbol": binance_symbol, "interval": interval, "limit": limit},
    )
    if resp.ok:
        data = resp.json()
        return [format_ohlc_row(row) for row in data]
    return []
