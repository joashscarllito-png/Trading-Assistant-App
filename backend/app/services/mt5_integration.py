import os

try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except Exception:
    MT5_AVAILABLE = False


def connect_mt5() -> bool:
    if not MT5_AVAILABLE:
        return False
    if not mt5.initialize():
        return False
    return True


def get_mt5_account_info() -> dict:
    if not connect_mt5():
        return {"connected": False, "message": "MetaTrader5 is not available or not initialized."}
    account_info = mt5.account_info()
    if account_info is None:
        return {"connected": False, "message": "Unable to retrieve MT5 account info."}
    return {
        "connected": True,
        "login": account_info.login,
        "name": account_info.name,
        "balance": account_info.balance,
        "equity": account_info.equity,
        "margin": account_info.margin,
        "margin_free": account_info.margin_free,
    }


def get_mt5_symbols() -> dict:
    if not connect_mt5():
        return {"connected": False, "symbols": [], "message": "MetaTrader5 is not available."}
    symbols = mt5.symbols_get()
    return {
        "connected": True,
        "symbols": [symbol.name for symbol in symbols],
    }


def get_mt5_positions() -> dict:
    if not connect_mt5():
        return {"connected": False, "positions": [], "message": "MetaTrader5 is not available."}
    positions = mt5.positions_get()
    if positions is None:
        return {"connected": True, "positions": []}
    return {
        "connected": True,
        "positions": [
            {
                "symbol": pos.symbol,
                "volume": pos.volume,
                "type": pos.type,
                "price_open": pos.price_open,
                "profit": pos.profit,
            }
            for pos in positions
        ],
    }
