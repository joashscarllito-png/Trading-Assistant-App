import { useEffect, useState } from 'react'
import {
  fetchQuote,
  fetchHistory,
  fetchSignal,
  fetchIndicatorData,
  calculateRisk,
  fetchMT5,
} from './api'
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts'

const defaultSymbol = 'BTC/USDT'

function App() {
  const [symbol, setSymbol] = useState(defaultSymbol)
  const [quote, setQuote] = useState(null)
  const [history, setHistory] = useState([])
  const [indicatorData, setIndicatorData] = useState(null)
  const [signal, setSignal] = useState(null)
  const [riskInput, setRiskInput] = useState({
    account_balance: 10000,
    risk_percent: 1,
    entry_price: 30000,
    stop_loss: 29500,
    take_profit: 31000,
    asset_type: 'crypto',
  })
  const [riskOutput, setRiskOutput] = useState(null)
  const [mt5Status, setMt5Status] = useState(null)
  const [mt5Symbols, setMt5Symbols] = useState([])
  const [mt5Positions, setMt5Positions] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    refreshDashboard(symbol)
    loadMt5()
  }, [])

  async function refreshDashboard(symbolToLoad) {
    setError(null)
    setLoading(true)
    try {
      const quoteData = await fetchQuote(symbolToLoad)
      setQuote(quoteData)
      const historyData = await fetchHistory(symbolToLoad, '1d', 100)
      setHistory(historyData.bars || [])
      const indicatorResult = await fetchIndicatorData(symbolToLoad, '1d', 100)
      setIndicatorData(indicatorResult)
      const signalData = await fetchSignal(symbolToLoad)
      setSignal(signalData)
    } catch (err) {
      setError(err.message || 'Unable to load market data')
      setQuote(null)
      setHistory([])
      setSignal(null)
    } finally {
      setLoading(false)
    }
  }

  async function loadMt5() {
    try {
      setError(null)
      const account = await fetchMT5('account')
      setMt5Status(account)
      if (account.connected) {
        const symbols = await fetchMT5('symbols')
        setMt5Symbols(symbols.symbols || [])
        const positions = await fetchMT5('positions')
        setMt5Positions(positions.positions || [])
      }
    } catch (err) {
      const message = err.message || 'Unable to load MT5 details'
      if (message.includes('MetaTrader5 integration is disabled')) {
        setMt5Status({ connected: false, message: 'MT5 integration disabled' })
        return
      }
      setError(message)
      setMt5Status({ connected: false, message: 'MT5 service unavailable' })
    }
  }

  function handleSymbolSubmit(event) {
    event.preventDefault()
    refreshDashboard(symbol)
  }

  async function handleRiskSubmit(event) {
    event.preventDefault()
    setError(null)
    try {
      const result = await calculateRisk(riskInput)
      setRiskOutput(result)
    } catch (err) {
      setError(err.message || 'Risk calculation failed')
      setRiskOutput(null)
    }
  }

  function renderHistoryTable() {
    if (!history.length) return <p>No history available.</p>
    return (
      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>Open</th>
            <th>High</th>
            <th>Low</th>
            <th>Close</th>
          </tr>
        </thead>
        <tbody>
          {history.slice(-10).map((row) => (
            <tr key={row.time}>
              <td>{new Date(row.time * 1000).toLocaleDateString()}</td>
              <td>{row.open}</td>
              <td>{row.high}</td>
              <td>{row.low}</td>
              <td>{row.close}</td>
            </tr>
          ))}
        </tbody>
      </table>
    )
  }

  function renderHistoryChart() {
    const source = indicatorData?.series || history.map((row) => ({
      time: row.time,
      close: row.close,
    }))
    if (!source.length) return <p>No chart data available.</p>
    const chartData = source.map((row) => ({
      time: new Date(row.time * 1000).toLocaleDateString(),
      close: row.close,
      ema_short: row.ema_short,
      ema_long: row.ema_long,
    }))
    return (
      <ResponsiveContainer width="100%" height={340}>
        <LineChart data={chartData} margin={{ top: 16, right: 16, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="rgba(255,255,255,0.08)" />
          <XAxis dataKey="time" stroke="#99aaff" tick={{ fontSize: 11 }} />
          <YAxis stroke="#99aaff" tick={{ fontSize: 11 }} width={60} />
          <Tooltip contentStyle={{ backgroundColor: '#0f1e39', border: '1px solid #3c5ba8' }} />
          <Line type="monotone" dataKey="close" stroke="#4d7cfe" strokeWidth={2} dot={false} />
          <Line type="monotone" dataKey="ema_short" stroke="#fbbf24" strokeWidth={1.8} dot={false} />
          <Line type="monotone" dataKey="ema_long" stroke="#22d3ee" strokeWidth={1.8} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    )
  }

  function renderOrderPreview() {
    if (!riskOutput || !quote || !signal) return null

    const direction = signal.suggestion.recommendation
    const title = direction === 'bullish' ? 'Long bias' : direction === 'bearish' ? 'Short bias' : 'Neutral plan'
    const entryPrice = riskInput.entry_price || quote.price
    return (
      <div className="order-preview">
        <h3>Trade Preview</h3>
        <p><strong>Bias:</strong> {title}</p>
        <p><strong>Entry:</strong> {entryPrice}</p>
        <p><strong>Stop Loss:</strong> {riskInput.stop_loss}</p>
        <p><strong>Take Profit:</strong> {riskInput.take_profit}</p>
        <p><strong>Risk Amount:</strong> {riskOutput.risk_amount}</p>
        <p><strong>Position Size:</strong> {riskOutput.position_size}</p>
        <p><strong>R/R:</strong> {riskOutput.risk_reward_ratio}:1</p>
      </div>
    )
  }

  function SignalAlert({ recommendation }) {
    const colors = {
      bullish: '#1bd48b',
      bearish: '#ff6b6b',
      neutral: '#facc15',
    }
    const text = {
      bullish: 'Bullish signal – use confirmation and manage risk carefully.',
      bearish: 'Bearish signal – consider resistance and risk before trade.',
      neutral: 'Neutral signal – market is mixed, wait for stronger confirmation.',
    }
    return (
      <div className="signal-alert" style={{ background: colors[recommendation] || '#64748b' }}>
        {text[recommendation] || 'Decision support only. Review the chart and risk metrics.'}
      </div>
    )
  }

  return (
    <div className="app-shell">
      <header>
        <h1>TradeMind AI</h1>
        <p>Decision-support dashboard for Forex and Crypto traders.</p>
      </header>

      {error && (
        <section className="panel error-box">
          <strong>Error:</strong> {error}
        </section>
      )}

      <section className="panel">
        <form onSubmit={handleSymbolSubmit} className="symbol-form">
          <label>
            Symbol
            <input value={symbol} onChange={(e) => setSymbol(e.target.value)} />
          </label>
          <button type="submit">Refresh</button>
        </form>

        <div className="row">
          <div className="card">
            <h2>Market Snapshot</h2>
            {quote ? (
              <div>
                <p><strong>{quote.symbol}</strong></p>
                <p>Price: {quote.price}</p>
                <p>Source: {quote.source}</p>
              </div>
            ) : (
              <p>Loading market quote...</p>
            )}
          </div>

          <div className="card">
            <h2>Signal Summary</h2>
            {signal ? (
              <div>
                <SignalAlert recommendation={signal.suggestion.recommendation} />
                <p>Recommendation: <strong>{signal.suggestion.recommendation}</strong></p>
                <p>RSI: {signal.indicators.rsi?.toFixed(2)}</p>
                <p>EMA Short: {signal.indicators.ema_short?.toFixed(4)}</p>
                <p>EMA Long: {signal.indicators.ema_long?.toFixed(4)}</p>
                <p>MACD Histogram: {signal.indicators.macd_histogram?.toFixed(4)}</p>
                <ul>
                  {signal.suggestion.reasons.map((reason, idx) => (
                    <li key={idx}>{reason}</li>
                  ))}
                </ul>
                {indicatorData?.indicators && (
                  <div className="indicator-summary">
                    <p>Trend: {indicatorData.indicators.ema_short_trend} / {indicatorData.indicators.ema_long_trend}</p>
                    <p>Recent Close: {indicatorData.indicators.recent_close.toFixed(4)}</p>
                  </div>
                )}
              </div>
            ) : (
              <p>Loading trading signal...</p>
            )}
          </div>
        </div>
      </section>

      <section className="panel">
        <h2>Price History</h2>
        {renderHistoryChart()}
        <div style={{ marginTop: '1rem' }}>{renderHistoryTable()}</div>
      </section>

      <section className="panel grid-two">
        <div className="card">
          <h2>Risk Management</h2>
          <form onSubmit={handleRiskSubmit} className="risk-form">
            <label>
              Account Balance
              <input
                type="number"
                value={riskInput.account_balance}
                onChange={(e) => setRiskInput({ ...riskInput, account_balance: parseFloat(e.target.value) })}
              />
            </label>
            <label>
              Risk %
              <input
                type="number"
                step="0.1"
                value={riskInput.risk_percent}
                onChange={(e) => setRiskInput({ ...riskInput, risk_percent: parseFloat(e.target.value) })}
              />
            </label>
            <label>
              Entry Price
              <input
                type="number"
                value={riskInput.entry_price}
                onChange={(e) => setRiskInput({ ...riskInput, entry_price: parseFloat(e.target.value) })}
              />
            </label>
            <label>
              Stop Loss
              <input
                type="number"
                value={riskInput.stop_loss}
                onChange={(e) => setRiskInput({ ...riskInput, stop_loss: parseFloat(e.target.value) })}
              />
            </label>
            <label>
              Take Profit
              <input
                type="number"
                value={riskInput.take_profit}
                onChange={(e) => setRiskInput({ ...riskInput, take_profit: parseFloat(e.target.value) })}
              />
            </label>
            <label>
              Asset Type
              <select
                value={riskInput.asset_type}
                onChange={(e) => setRiskInput({ ...riskInput, asset_type: e.target.value })}
              >
                <option value="crypto">Crypto</option>
                <option value="forex">Forex</option>
              </select>
            </label>
            <button type="submit">Calculate</button>
          </form>

          {riskOutput && (
            <>
              <div className="result-box">
                <p>Risk Amount: {riskOutput.risk_amount}</p>
                <p>Position Size: {riskOutput.position_size}</p>
                <p>Expected Loss: {riskOutput.expected_loss}</p>
                <p>Expected Profit: {riskOutput.expected_profit}</p>
                <p>R/R Ratio: {riskOutput.risk_reward_ratio}</p>
              </div>
              {renderOrderPreview()}
            </>
          )}
        </div>

        <div className="card">
          <h2>MT5 Integration</h2>
          {mt5Status ? (
            <div>
              <p>Connected: {mt5Status.connected ? 'Yes' : 'No'}</p>
              <p>{mt5Status.message || 'Connected to MetaTrader5'}</p>
              {mt5Symbols.length > 0 && (
                <div>
                  <h3>Available Symbols</h3>
                  <ul className="status-list">
                    {mt5Symbols.slice(0, 8).map((symbolName) => (
                      <li key={symbolName}>{symbolName}</li>
                    ))}
                  </ul>
                </div>
              )}
              {mt5Positions.length > 0 && (
                <div>
                  <h3>Open Positions</h3>
                  <ul className="status-list">
                    {mt5Positions.map((position, idx) => (
                      <li key={idx}>
                        {position.symbol}: {position.volume} @ {position.price_open} ({position.profit})
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ) : (
            <p>Checking MT5 connection...</p>
          )}
        </div>
      </section>
    </div>
  )
}

export default App
