from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.trading.zerodha_order_rules import (
    IST,
    ist_day_bounds,
    is_regular_session,
    kite_token_expiry,
    to_ist,
    validate_order,
)


def valid_order(**overrides):
    values = {
        "exchange": "NSE",
        "side": "BUY",
        "product": "CNC",
        "quantity": 10,
        "limit_price": 100.00,
        "last_price": 100.00,
        "now": datetime(2026, 12, 21, 10, 0, tzinfo=IST),
        "max_order_value": 10000.00,
        "max_price_deviation_percent": 3.0,
        "orders_placed_today": 0,
        "max_orders_per_day": 10,
        "has_open_order_same_side": False,
        "sellable_quantity": 0,
    }
    values.update(overrides)
    return validate_order(**values)


def test_to_ist_converts_aware_datetime():
    utc_value = datetime(2026, 12, 21, 4, 0, tzinfo=ZoneInfo("UTC"))
    result = to_ist(utc_value)
    assert result.hour == 9
    assert result.minute == 30
    assert result.tzinfo == IST


def test_to_ist_rejects_naive_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        to_ist(datetime(2026, 12, 21, 10, 0))


@pytest.mark.parametrize(
    ("hour", "minute", "second", "expected"),
    [
        (9, 14, 59, False),
        (9, 15, 0, True),
        (15, 29, 59, True),
        (15, 30, 0, False),
    ],
)
def test_regular_session_boundaries(hour, minute, second, expected):
    now = datetime(2026, 12, 21, hour, minute, second, tzinfo=IST)
    assert is_regular_session(now) is expected


def test_regular_session_rejects_weekend():
    saturday = datetime(2026, 12, 19, 11, 0, tzinfo=IST)
    assert is_regular_session(saturday) is False


def test_ist_day_bounds():
    now = datetime(2026, 12, 20, 20, 0, tzinfo=ZoneInfo("UTC"))
    start, end = ist_day_bounds(now)
    assert start == datetime(2026, 12, 21, 0, 0, tzinfo=IST)
    assert end == datetime(2026, 12, 22, 0, 0, tzinfo=IST)
    assert end - start == timedelta(days=1)


@pytest.mark.parametrize(
    ("login_time", "expected_expiry"),
    [
        (
            datetime(2026, 12, 21, 5, 59, tzinfo=IST),
            datetime(2026, 12, 21, 6, 0, tzinfo=IST),
        ),
        (
            datetime(2026, 12, 21, 6, 0, tzinfo=IST),
            datetime(2026, 12, 22, 6, 0, tzinfo=IST),
        ),
        (
            datetime(2026, 12, 21, 15, 30, tzinfo=IST),
            datetime(2026, 12, 22, 6, 0, tzinfo=IST),
        ),
    ],
)
def test_kite_token_expiry(login_time, expected_expiry):
    assert kite_token_expiry(login_time) == expected_expiry


def test_valid_buy_order_is_allowed():
    result = valid_order()
    assert result.allowed is True
    assert result.reasons == []


def test_exact_price_deviation_limit_is_allowed():
    result = valid_order(limit_price=103.00, last_price=100.00)
    assert result.allowed is True


def test_price_deviation_above_limit_is_rejected():
    result = valid_order(limit_price=103.01, last_price=100.00)
    assert result.allowed is False
    assert any("from last price" in reason for reason in result.reasons)


@pytest.mark.parametrize(
    ("overrides", "expected_reason"),
    [
        ({"exchange": "NYSE"}, "Exchange must be"),
        ({"side": "HOLD"}, "Side must be"),
        ({"product": "NRML"}, "Product must be"),
        ({"quantity": 0}, "Quantity must be greater"),
        ({"quantity": -1}, "Quantity must be greater"),
        ({"limit_price": 0}, "Limit price must be"),
        ({"limit_price": -1}, "Limit price must be"),
        (
            {"now": datetime(2026, 12, 19, 11, 0, tzinfo=IST)},
            "session is closed",
        ),
        ({"last_price": None}, "Last traded price is unavailable"),
        ({"last_price": 0}, "Last traded price is unavailable"),
        ({"quantity": 101}, "exceeds the per-order limit"),
        ({"orders_placed_today": 10}, "Daily order limit reached"),
        ({"has_open_order_same_side": True}, "An open order already exists"),
        (
            {"side": "SELL", "quantity": 11, "sellable_quantity": 10},
            "exceeds sellable quantity",
        ),
    ],
)
def test_invalid_orders_are_rejected(overrides, expected_reason):
    result = valid_order(**overrides)
    assert result.allowed is False
    assert any(expected_reason in reason for reason in result.reasons)


def test_sell_within_sellable_quantity_is_allowed():
    result = valid_order(
        side="SELL",
        quantity=10,
        sellable_quantity=10,
    )
    assert result.allowed is True


def test_multiple_order_violations_are_reported():
    result = valid_order(
        exchange="NYSE",
        quantity=0,
        last_price=None,
        orders_placed_today=10,
        has_open_order_same_side=True,
    )
    assert result.allowed is False
    assert len(result.reasons) >= 5
