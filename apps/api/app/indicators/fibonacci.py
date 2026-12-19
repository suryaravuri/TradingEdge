"""Confirmed-swing Fibonacci retracement and extension analysis."""
from __future__ import annotations

import math
import pandas as pd

RETRACEMENT_RATIOS = (0.236, 0.382, 0.500, 0.618, 0.786)
EXTENSION_RATIOS = (1.272, 1.618, 2.000)
EVIDENCE_STATUS = "RESEARCH_SIGNAL_NOT_BACKTEST_VALIDATED"


def calculate_fibonacci(
    candles: list[dict],
    *,
    swing_window: int = 5,
    tolerance_pct: float = 0.005,
) -> dict:
    if swing_window < 1:
        raise ValueError("Fibonacci swing_window must be at least 1")
    if not math.isfinite(tolerance_pct) or tolerance_pct <= 0:
        raise ValueError("Fibonacci tolerance_pct must be finite and positive")
    if not candles:
        return _empty(None, swing_window)
    frame = pd.DataFrame(candles)
    required = {"open", "high", "low", "close"}
    if not required.issubset(frame.columns):
        raise ValueError(f"Fibonacci input missing columns: {sorted(required - set(frame.columns))}")
    values = frame[list(required)].astype(float)
    if not values.map(lambda x: math.isfinite(x) and x > 0).all().all():
        raise ValueError("Fibonacci OHLC inputs must be finite and positive")
    if ((values.high < values.low) | (values.open < values.low) | (values.open > values.high)
            | (values.close < values.low) | (values.close > values.high)).any():
        raise ValueError("Fibonacci OHLC values are inconsistent")

    pivots = []
    for i in range(swing_window, len(frame) - swing_window):
        before, after = frame.iloc[i-swing_window:i], frame.iloc[i+1:i+swing_window+1]
        is_high = frame.high.iloc[i] > before.high.max() and frame.high.iloc[i] > after.high.max()
        is_low = frame.low.iloc[i] < before.low.min() and frame.low.iloc[i] < after.low.min()
        if is_high == is_low:
            continue
        kind = "HIGH" if is_high else "LOW"
        price = float(frame.high.iloc[i] if is_high else frame.low.iloc[i])
        point = {"index": i, "kind": kind, "price": price}
        if "timestamp" in frame and pd.notna(frame.timestamp.iloc[i]):
            point["timestamp"] = frame.timestamp.iloc[i].isoformat()
        else:
            point["timestamp"] = None
        if pivots and pivots[-1]["kind"] == kind:
            more_extreme = price >= pivots[-1]["price"] if kind == "HIGH" else price <= pivots[-1]["price"]
            if more_extreme:
                pivots[-1] = point
        else:
            pivots.append(point)
    if len(pivots) < 2:
        return _empty(float(values.close.iloc[-1]), swing_window)
    start, end = pivots[-2:]
    bullish = start["kind"] == "LOW" and end["kind"] == "HIGH"
    bearish = start["kind"] == "HIGH" and end["kind"] == "LOW"
    if not (bullish or bearish):
        return _empty(float(values.close.iloc[-1]), swing_window)

    low, high = sorted((start["price"], end["price"]))
    span = high - low
    if span <= 0:
        return _empty(float(values.close.iloc[-1]), swing_window)
    close, current = float(values.close.iloc[-1]), frame.iloc[-1]
    retracements = [
        {"ratio": ratio, "price": high - span * ratio if bullish else low + span * ratio}
        for ratio in RETRACEMENT_RATIOS
    ]
    extensions = [
        {"ratio": ratio, "price": low + span * ratio if bullish else high - span * ratio}
        for ratio in EXTENSION_RATIOS
    ]
    touched = [
        level for level in retracements
        if float(current.low) <= level["price"] * (1 + tolerance_pct)
        and float(current.high) >= level["price"] * (1 - tolerance_pct)
    ]
    nearest = min(touched or retracements, key=lambda x: abs(close - x["price"]))
    tolerance = max(abs(nearest["price"]) * tolerance_pct, 1e-9)
    if bullish and close < low - tolerance:
        setup, confirmation = "BULLISH_SWING_INVALIDATED", "NONE"
    elif bearish and close > high + tolerance:
        setup, confirmation = "BEARISH_SWING_INVALIDATED", "NONE"
    elif bullish and close > high + tolerance:
        setup, confirmation = "BULLISH_BREAKOUT_ABOVE_SWING", "BREAKOUT"
    elif bearish and close < low - tolerance:
        setup, confirmation = "BEARISH_BREAKDOWN_BELOW_SWING", "BREAKDOWN"
    elif touched and bullish and close > nearest["price"] and close > float(current.open):
        setup, confirmation = "BULLISH_RETRACEMENT_REJECTION", "BULLISH_REJECTION"
    elif touched and bearish and close < nearest["price"] and close < float(current.open):
        setup, confirmation = "BEARISH_RETRACEMENT_REJECTION", "BEARISH_REJECTION"
    elif touched:
        setup, confirmation = "RETRACEMENT_ZONE_WATCH", "UNCONFIRMED"
    else:
        setup, confirmation = "WAITING_FOR_RETRACEMENT", "NONE"

    eligible = [x for x in extensions if x["price"] > close] if bullish else [x for x in extensions if x["price"] < close]
    next_extension = (min(eligible, key=lambda x: x["price"]) if bullish else max(eligible, key=lambda x: x["price"])) if eligible else None
    levels = [
        {"category": "RETRACEMENT", "ratio": x["ratio"], "price": round(x["price"], 4)}
        for x in retracements
    ] + [
        {"category": "EXTENSION", "ratio": x["ratio"], "price": round(x["price"], 4)}
        for x in extensions
    ]
    return {
        "fibonacci_direction": "UP" if bullish else "DOWN",
        "fibonacci_setup": setup,
        "fibonacci_confirmation": confirmation,
        "fibonacci_nearest_ratio": nearest["ratio"],
        "fibonacci_nearest_level": round(nearest["price"], 4),
        "fibonacci_distance_pct": round(abs(close - nearest["price"]) / abs(nearest["price"]) * 100, 4),
        "fibonacci_next_extension_ratio": next_extension["ratio"] if next_extension else None,
        "fibonacci_next_extension_price": round(next_extension["price"], 4) if next_extension else None,
        "fibonacci_swing_start_price": round(start["price"], 4),
        "fibonacci_swing_end_price": round(end["price"], 4),
        "fibonacci_swing_start_timestamp": start["timestamp"],
        "fibonacci_swing_end_timestamp": end["timestamp"],
        "fibonacci_swing_window": swing_window,
        "fibonacci_evidence_status": EVIDENCE_STATUS,
        "fibonacci_levels": levels,
    }


def _empty(close: float | None, window: int) -> dict:
    return {
        "fibonacci_direction": "UNAVAILABLE",
        "fibonacci_setup": "INSUFFICIENT_SWINGS",
        "fibonacci_confirmation": "NONE",
        "fibonacci_nearest_ratio": None,
        "fibonacci_nearest_level": None,
        "fibonacci_distance_pct": None,
        "fibonacci_next_extension_ratio": None,
        "fibonacci_next_extension_price": None,
        "fibonacci_swing_start_price": None,
        "fibonacci_swing_end_price": None,
        "fibonacci_swing_start_timestamp": None,
        "fibonacci_swing_end_timestamp": None,
        "fibonacci_swing_window": window,
        "fibonacci_evidence_status": EVIDENCE_STATUS,
        "fibonacci_levels": [],
    }


def add_technical_confluence(ichimoku_alignment: str, fibonacci_setup: str) -> str:
    if ichimoku_alignment == "BULLISH" and fibonacci_setup == "BULLISH_RETRACEMENT_REJECTION":
        return "BULLISH_CONFLUENCE"
    if ichimoku_alignment == "BEARISH" and fibonacci_setup == "BEARISH_RETRACEMENT_REJECTION":
        return "BEARISH_CONFLUENCE"
    if ichimoku_alignment in ("BULLISH", "BEARISH"):
        return f"ICHIMOKU_{ichimoku_alignment}_ONLY"
    if fibonacci_setup in ("BULLISH_RETRACEMENT_REJECTION", "BEARISH_RETRACEMENT_REJECTION"):
        return "FIBONACCI_ONLY"
    return "NO_CONFIRMED_CONFLUENCE"
