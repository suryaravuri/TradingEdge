"""Causal Ichimoku Cloud calculations for TradingEdge market indicators."""
from __future__ import annotations

import math
import pandas as pd


def calculate_ichimoku(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    *,
    conversion_period: int = 9,
    base_period: int = 26,
    span_b_period: int = 52,
    displacement: int = 26,
) -> dict:
    if not (len(highs) == len(lows) == len(closes)) or not closes:
        raise ValueError("Ichimoku OHLC arrays must be non-empty and equal length")
    if any(p <= 0 for p in (conversion_period, base_period, span_b_period, displacement)):
        raise ValueError("Ichimoku periods and displacement must be positive")
    if not conversion_period <= base_period <= span_b_period:
        raise ValueError("Ichimoku periods must satisfy conversion <= base <= span B")
    frame = pd.DataFrame({"high": highs, "low": lows, "close": closes}, dtype=float)
    if not all(pd.Series(frame[c]).map(lambda x: math.isfinite(float(x)) and x > 0).all() for c in frame):
        raise ValueError("Ichimoku OHLC inputs must be finite and positive")
    if ((frame.high < frame.low) | (frame.close < frame.low) | (frame.close > frame.high)).any():
        raise ValueError("Ichimoku OHLC values are inconsistent")

    def midpoint(period: int) -> pd.Series:
        return (frame.high.rolling(period, min_periods=period).max()
                + frame.low.rolling(period, min_periods=period).min()) / 2.0

    tenkan = midpoint(conversion_period)
    kijun = midpoint(base_period)
    projected_a = (tenkan + kijun) / 2.0
    projected_b = midpoint(span_b_period)
    visible_a = projected_a.shift(displacement)
    visible_b = projected_b.shift(displacement)
    close = frame.close
    past_close = close.shift(displacement)

    ready = pd.notna(visible_a.iloc[-1]) and pd.notna(visible_b.iloc[-1])
    top = max(visible_a.iloc[-1], visible_b.iloc[-1]) if ready else None
    bottom = min(visible_a.iloc[-1], visible_b.iloc[-1]) if ready else None
    price = float(close.iloc[-1])
    cloud_position = (
        "ABOVE_CLOUD" if ready and price > top else
        "BELOW_CLOUD" if ready and price < bottom else
        "INSIDE_CLOUD" if ready else "INSUFFICIENT_DATA"
    )
    tk_ready = pd.notna(tenkan.iloc[-1]) and pd.notna(kijun.iloc[-1])
    previous_ready = len(frame) > 1 and pd.notna(tenkan.iloc[-2]) and pd.notna(kijun.iloc[-2])
    tk_cross = "INSUFFICIENT_DATA"
    if tk_ready:
        tk_cross = "NO_CROSS"
        if previous_ready and tenkan.iloc[-1] > kijun.iloc[-1] and tenkan.iloc[-2] <= kijun.iloc[-2]:
            tk_cross = "BULLISH_CROSS"
        elif previous_ready and tenkan.iloc[-1] < kijun.iloc[-1] and tenkan.iloc[-2] >= kijun.iloc[-2]:
            tk_cross = "BEARISH_CROSS"
    chikou = (
        "BULLISH" if pd.notna(past_close.iloc[-1]) and price > past_close.iloc[-1] else
        "BEARISH" if pd.notna(past_close.iloc[-1]) and price < past_close.iloc[-1] else
        "NEUTRAL" if pd.notna(past_close.iloc[-1]) else "INSUFFICIENT_DATA"
    )
    projected_bias = (
        "BULLISH" if pd.notna(projected_a.iloc[-1]) and pd.notna(projected_b.iloc[-1]) and projected_a.iloc[-1] > projected_b.iloc[-1] else
        "BEARISH" if pd.notna(projected_a.iloc[-1]) and pd.notna(projected_b.iloc[-1]) and projected_a.iloc[-1] < projected_b.iloc[-1] else
        "FLAT" if pd.notna(projected_a.iloc[-1]) and pd.notna(projected_b.iloc[-1]) else "INSUFFICIENT_DATA"
    )
    alignment = "INSUFFICIENT_DATA"
    if ready and tk_ready and chikou != "INSUFFICIENT_DATA":
        alignment = (
            "BULLISH" if price > top and tenkan.iloc[-1] > kijun.iloc[-1] and chikou == "BULLISH" else
            "BEARISH" if price < bottom and tenkan.iloc[-1] < kijun.iloc[-1] and chikou == "BEARISH" else
            "NEUTRAL_IN_CLOUD" if bottom <= price <= top else "MIXED"
        )
    return {
        "ichimoku_tenkan": _last(tenkan),
        "ichimoku_kijun": _last(kijun),
        "ichimoku_senkou_a": _last(visible_a),
        "ichimoku_senkou_b": _last(visible_b),
        "ichimoku_cloud_top": top,
        "ichimoku_cloud_bottom": bottom,
        "ichimoku_cloud_position": cloud_position,
        "ichimoku_projected_senkou_a": _last(projected_a),
        "ichimoku_projected_senkou_b": _last(projected_b),
        "ichimoku_projected_cloud_bias": projected_bias,
        "ichimoku_tk_cross": tk_cross,
        "ichimoku_chikou_confirmation": chikou,
        "ichimoku_alignment": alignment,
    }


def _last(series: pd.Series) -> float | None:
    value = series.iloc[-1]
    return round(float(value), 4) if pd.notna(value) else None
