from sqlalchemy import select
from sqlalchemy.orm import Session

from app.market.sessions import session_for_stock
from app.indicators import (
    calculate_atr,
    calculate_ema,
    calculate_macd,
    calculate_rsi,
    calculate_session_vwap,
)
from app.indicators.ichimoku import calculate_ichimoku
from app.indicators.fibonacci import calculate_fibonacci, add_technical_confluence
from app.models.market_candle import MarketCandle
from app.models.stock import Stock
from app.schemas.market import MarketTimeframe


class IndicatorService:

    @staticmethod
    def get_indicators(
        db: Session,
        symbol: str,
        timeframe: MarketTimeframe,
    ) -> dict:
        symbol = symbol.strip().upper()
        stock = db.scalar(select(Stock).where(Stock.symbol == symbol))
        if stock is None:
            raise ValueError(f"Stock '{symbol}' not found")

        candle_stmt = (
            select(MarketCandle)
            .where(
                MarketCandle.stock_id == stock.stock_id,
                MarketCandle.timeframe == timeframe.value,
            )
            .order_by(MarketCandle.candle_time.desc())
            .limit(250)
        )
        candles = list(db.scalars(candle_stmt).all())
        if not candles:
            raise ValueError(f"No candle data found for {symbol} / {timeframe.value}")
        candles.reverse()

        closes = [float(c.close_price) for c in candles]
        highs = [float(c.high_price) for c in candles]
        lows = [float(c.low_price) for c in candles]
        volumes = [float(c.volume or 0) for c in candles]

        market_tz = session_for_stock(stock).tz
        timestamps = [c.candle_time.astimezone(market_tz) for c in candles]

        ema_9 = calculate_ema(closes, 9)
        ema_20 = calculate_ema(closes, 20)
        ema_50 = calculate_ema(closes, 50)
        rsi_14 = calculate_rsi(closes, 14)
        macd_line, macd_signal, macd_histogram = calculate_macd(closes)
        atr_14 = calculate_atr(highs=highs, lows=lows, closes=closes, period=14)
        session_vwap = calculate_session_vwap(
            timestamps=timestamps,
            highs=highs,
            lows=lows,
            closes=closes,
            volumes=volumes,
        )

        # Ichimoku uses only current and historical candles. The visible cloud
        # is displacement-aligned; projected spans are returned separately.
        ichimoku = calculate_ichimoku(highs, lows, closes)

        # Fibonacci anchors are confirmed pivots with a configurable right-side
        # confirmation window. Signals remain research-only until backtested.
        fib_candles = [
            {
                "timestamp": candle.candle_time,
                "open": float(candle.open_price),
                "high": float(candle.high_price),
                "low": float(candle.low_price),
                "close": float(candle.close_price),
            }
            for candle in candles
        ]
        fibonacci = calculate_fibonacci(fib_candles)
        confluence = add_technical_confluence(
            ichimoku["ichimoku_alignment"],
            fibonacci["fibonacci_setup"],
        )

        latest = candles[-1]
        return {
            "symbol": symbol,
            "timeframe": timeframe.value,
            "timestamp": latest.candle_time,
            "close": float(latest.close_price),
            "ema_9": IndicatorService._round_value(ema_9[-1]),
            "ema_20": IndicatorService._round_value(ema_20[-1]),
            "ema_50": IndicatorService._round_value(ema_50[-1]),
            "rsi_14": IndicatorService._round_value(rsi_14[-1]),
            "macd": IndicatorService._round_value(macd_line[-1]),
            "macd_signal": IndicatorService._round_value(macd_signal[-1]),
            "macd_histogram": IndicatorService._round_value(macd_histogram[-1]),
            "atr_14": IndicatorService._round_value(atr_14[-1]),
            "session_vwap": IndicatorService._round_value(session_vwap[-1]),
            "candle_count": len(candles),
            **ichimoku,
            **{key: value for key, value in fibonacci.items() if key != "fibonacci_levels"},
            "technical_confluence": confluence,
            "fibonacci_levels": fibonacci["fibonacci_levels"],
        }

    @staticmethod
    def _round_value(value: float | None, digits: int = 4) -> float | None:
        if value is None:
            return None
        return round(value, digits)
