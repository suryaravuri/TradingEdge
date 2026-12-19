# TradingEdge Technical Analysis

## Ichimoku Cloud and Fibonacci analysis

The authenticated `GET /api/v1/indicators/{symbol}?timeframe=...` response includes the existing EMA, RSI, MACD, ATR and session VWAP values plus:

- **Ichimoku Cloud:** Tenkan-sen (9), Kijun-sen (26), Senkou Span A/B (52), visible cloud position, projected cloud bias, Tenkan/Kijun cross, Chikou confirmation, and a strict alignment state.
- **Fibonacci:** confirmed swing-based 23.6%, 38.2%, 50%, 61.8%, and 78.6% retracements; 1.272, 1.618, and 2.0 extensions; nearest retracement, rejection/watch/wait/breakout/invalidation state, and next extension objective.
- **Technical confluence:** bullish or bearish confluence is reported only when Ichimoku alignment and a same-direction Fibonacci retracement rejection agree.

### Calculation and safety notes

- Ichimoku uses the standard 9/26/52 periods and 26-candle displacement. Visible cloud values are shifted to the candle where the cloud is displayed; projected spans are separate fields.
- Chikou confirmation compares the current close with the close 26 candles earlier; no future candle data is used.
- Fibonacci swing points require five candles to the right to confirm by default. The current, still-forming extreme is not treated as a confirmed pivot.
- Fibonacci levels and confluence are **research signals, not backtest-validated recommendations or probabilities**. They do not place broker orders or change any trading-enable setting.
- No database schema change or migration is required. Existing market-candle data is read only.

Run the focused tests from `apps/api`:

```powershell
python -m pytest tests/test_technical_indicators.py -v
```
