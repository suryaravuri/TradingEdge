from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class IndicatorResponse(BaseModel):
    symbol: str
    timeframe: str
    timestamp: datetime
    close: float

    ema_9: float | None
    ema_20: float | None
    ema_50: float | None
    rsi_14: float | None
    macd: float | None
    macd_signal: float | None
    macd_histogram: float | None
    atr_14: float | None
    session_vwap: float | None
    candle_count: int

    # Ichimoku Cloud (9, 26, 52; displacement 26)
    ichimoku_tenkan: float | None = None
    ichimoku_kijun: float | None = None
    ichimoku_senkou_a: float | None = None
    ichimoku_senkou_b: float | None = None
    ichimoku_cloud_top: float | None = None
    ichimoku_cloud_bottom: float | None = None
    ichimoku_cloud_position: str
    ichimoku_projected_senkou_a: float | None = None
    ichimoku_projected_senkou_b: float | None = None
    ichimoku_projected_cloud_bias: str
    ichimoku_tk_cross: str
    ichimoku_chikou_confirmation: str
    ichimoku_alignment: str

    # Fibonacci retracement/extension and strict Ichimoku confluence
    fibonacci_direction: str
    fibonacci_setup: str
    fibonacci_confirmation: str
    fibonacci_nearest_ratio: float | None = None
    fibonacci_nearest_level: float | None = None
    fibonacci_distance_pct: float | None = None
    fibonacci_next_extension_ratio: float | None = None
    fibonacci_next_extension_price: float | None = None
    fibonacci_swing_start_price: float | None = None
    fibonacci_swing_end_price: float | None = None
    fibonacci_swing_start_timestamp: str | None = None
    fibonacci_swing_end_timestamp: str | None = None
    fibonacci_swing_window: int
    fibonacci_evidence_status: str
    technical_confluence: str
    fibonacci_levels: list[dict[str, Any]] = Field(default_factory=list)
