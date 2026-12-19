import pandas as pd
import pytest

from app.indicators.ichimoku import calculate_ichimoku
from app.indicators.fibonacci import calculate_fibonacci, add_technical_confluence


def rising_candles(count=140):
    close = [100.0 + i * 0.25 for i in range(count)]
    return [
        {"timestamp": pd.Timestamp("2025-01-01", tz="UTC") + pd.Timedelta(days=i),
         "open": value, "high": value + 1, "low": value - 1,
         "close": value, "volume": 1000}
        for i, value in enumerate(close)
    ]


def test_ichimoku_returns_standard_cloud_and_alignment_fields():
    candles = rising_candles()
    result = calculate_ichimoku(
        [c["high"] for c in candles],
        [c["low"] for c in candles],
        [c["close"] for c in candles],
    )
    assert result["ichimoku_tenkan"] is not None
    assert result["ichimoku_kijun"] is not None
    assert result["ichimoku_senkou_a"] is not None
    assert result["ichimoku_senkou_b"] is not None
    assert result["ichimoku_chikou_confirmation"] == "BULLISH"
    assert result["ichimoku_alignment"] in {"BULLISH", "MIXED", "NEUTRAL_IN_CLOUD"}


def test_ichimoku_requires_full_visible_cloud_history():
    candles = rising_candles(77)
    result = calculate_ichimoku(
        [c["high"] for c in candles],
        [c["low"] for c in candles],
        [c["close"] for c in candles],
    )
    assert result["ichimoku_senkou_b"] is None
    assert result["ichimoku_cloud_position"] == "INSUFFICIENT_DATA"
    assert result["ichimoku_alignment"] == "INSUFFICIENT_DATA"


def test_ichimoku_rejects_invalid_ohlc():
    with pytest.raises(ValueError, match="inconsistent"):
        calculate_ichimoku([10, 11], [9, 10], [12, 10])


def test_fibonacci_confirms_latest_retracement_rejection_and_extension():
    closes = [105, 100, 95, 90, 85, 90, 96, 103, 110, 118, 130, 107, 109]
    candles = []
    for i, close in enumerate(closes):
        opening = 108 if i == len(closes) - 1 else close
        candles.append({
            "timestamp": pd.Timestamp("2025-01-01", tz="UTC") + pd.Timedelta(days=i),
            "open": opening, "high": close + 1, "low": close - 1, "close": close,
        })
    result = calculate_fibonacci(candles, swing_window=2)
    assert result["fibonacci_direction"] == "UP"
    assert result["fibonacci_setup"] == "BULLISH_RETRACEMENT_REJECTION"
    assert result["fibonacci_nearest_ratio"] == pytest.approx(0.5)
    assert result["fibonacci_nearest_level"] == pytest.approx(107.5)
    assert result["fibonacci_next_extension_ratio"] == pytest.approx(1.272)
    assert len(result["fibonacci_levels"]) == 8
    assert result["fibonacci_evidence_status"] == "RESEARCH_SIGNAL_NOT_BACKTEST_VALIDATED"


def test_fibonacci_requires_confirmed_swings_and_validates_tolerance():
    assert calculate_fibonacci(rising_candles(60))["fibonacci_setup"] == "INSUFFICIENT_SWINGS"
    with pytest.raises(ValueError, match="tolerance_pct"):
        calculate_fibonacci(rising_candles(), tolerance_pct=0)


def test_technical_confluence_requires_both_indicators_to_agree():
    assert add_technical_confluence(
        "BULLISH", "BULLISH_RETRACEMENT_REJECTION"
    ) == "BULLISH_CONFLUENCE"
    assert add_technical_confluence(
        "BULLISH", "WAITING_FOR_RETRACEMENT"
    ) == "ICHIMOKU_BULLISH_ONLY"
    assert add_technical_confluence(
        "MIXED", "BEARISH_RETRACEMENT_REJECTION"
    ) == "FIBONACCI_ONLY"
