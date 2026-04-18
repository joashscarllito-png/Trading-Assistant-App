# TradeMind AI

TradeMind AI is a decision-support platform for traders that combines market data, technical analysis, risk management, and optional MetaTrader 5 integration.

## System Design

### Architecture

- Backend: Python + FastAPI
  - Market data ingestion from public trading APIs
  - Technical indicator engine for EMA, RSI, MACD
  - Trade signal suggestion logic for decision support
  - Risk management calculator exposed as an API
  - Optional MT5 integration for read-only account and symbol information

- Frontend: React + Vite
  - Dashboard for market quotes, charts, and signals
  - Signal panel with indicator summaries
  - Risk calculator interface
  - MT5 status and connection information

### Data Flow

1. User selects a symbol in the dashboard.
2. Frontend requests quote, historical bars, and signal data from the backend.
3. Backend fetches the latest market data, computes EMA/RSI/MACD, and returns decision support output.
4. User reviews signals and risk metrics before making the trade.

## Trading Logic

- EMA crossover: short EMA crossing above long EMA signals bullish, below signals bearish.
- RSI: overbought and oversold levels are used for momentum confirmation.
- MACD histogram: trend strength and momentum are weighted into the signal.
- Risk management: trade size and risk/reward are computed from stop loss, take profit, and account balance.

## API Endpoints

- `GET /api/market/quote?symbol=BTC/USDT`
- `GET /api/market/history?symbol=BTC/USDT&interval=1d&limit=100`
- `GET /api/analysis/signal?symbol=BTC/USDT`
- `POST /api/risk/calc`
- `GET /api/mt5/account`
- `GET /api/mt5/symbols`
- `GET /api/mt5/positions`

## Running the Backend

1. Copy `backend/.env.example` to `backend/.env` and update values if needed.
2. Install dependencies and start the API:

```powershell
cd "c:\Users\Mackson\Documents\Trading Assistant App\backend"
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Running the Frontend

1. Copy `frontend/.env.example` to `frontend/.env` and update `VITE_API_BASE` if the backend runs on a different URL.
2. Install dependencies and start the UI:

```powershell
cd "c:\Users\Mackson\Documents\Trading Assistant App\frontend"
npm install
npm run dev
```

## Notes

- TradeMind AI supports decision support only; it does not promise profits.
- MT5 integration is optional and may require `MetaTrader5` package and a local MT5 terminal.
- Use signals as reference information, not as an automated trading system.
