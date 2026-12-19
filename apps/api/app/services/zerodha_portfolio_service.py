"""Read-only portfolio snapshot for the authenticated Zerodha account.

This service deliberately does not place, modify, or cancel orders and does not
persist broker data. Historical portfolio performance requires a separately
approved snapshot-storage design; the current response reports broker-provided
current and day-change values only.
"""
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.models.user import AppUser
from app.services.zerodha_auth_service import ZerodhaAuthService


def _number(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _holding(row: dict) -> dict:
    quantity = int(row.get("quantity") or 0)
    t1_quantity = int(row.get("t1_quantity") or 0)
    total_quantity = quantity + t1_quantity
    average_price = _number(row.get("average_price"))
    last_price = _number(row.get("last_price"))
    close_price = _number(row.get("close_price"))
    invested_value = average_price * total_quantity
    current_value = last_price * total_quantity
    day_change = (last_price - close_price) * total_quantity
    return {
        "symbol": row.get("tradingsymbol", ""),
        "exchange": row.get("exchange", ""),
        "quantity": total_quantity,
        "available_quantity": quantity,
        "t1_quantity": t1_quantity,
        "average_price": average_price,
        "last_price": last_price,
        "close_price": close_price,
        "invested_value": invested_value,
        "current_value": current_value,
        "pnl": current_value - invested_value,
        "day_change": day_change,
        "day_change_percent": _number(row.get("day_change_percentage")),
    }


def _position(row: dict) -> dict:
    quantity = int(row.get("quantity") or 0)
    average_price = _number(row.get("average_price"))
    last_price = _number(row.get("last_price"))
    return {
        "symbol": row.get("tradingsymbol", ""),
        "exchange": row.get("exchange", ""),
        "product": row.get("product", ""),
        "quantity": quantity,
        "average_price": average_price,
        "last_price": last_price,
        "pnl": _number(row.get("pnl")),
        "day_pnl": _number(row.get("day_m2m")),
        "unrealised": _number(row.get("unrealised")),
        "realised": _number(row.get("realised")),
    }


class ZerodhaPortfolioService:
    @staticmethod
    def snapshot(db: Session, user: AppUser) -> dict:
        client, session = ZerodhaAuthService.client_for(db, user)
        profile = client.profile()
        holdings = [_holding(row) for row in client.holdings()]
        raw_positions = client.positions()
        positions = [
            _position(row)
            for row in raw_positions.get("net", [])
            if int(row.get("quantity") or 0) != 0
        ]

        invested_value = sum(item["invested_value"] for item in holdings)
        current_value = sum(item["current_value"] for item in holdings)
        total_pnl = current_value - invested_value
        day_pnl = sum(item["day_change"] for item in holdings)

        return {
            "market": "IN",
            "broker": "ZERODHA",
            "account": {
                "account_id": profile.get("user_id") or session.kite_user_id,
                "account_name": profile.get("user_name") or session.kite_user_name,
            },
            "currency": "INR",
            "synced_at": datetime.now(timezone.utc).isoformat(),
            "token_expires_at": session.expires_at.isoformat(),
            "summary": {
                "holdings_count": len(holdings),
                "positions_count": len(positions),
                "invested_value": invested_value,
                "current_value": current_value,
                "total_pnl": total_pnl,
                "total_pnl_percent": (
                    (total_pnl / invested_value) * 100 if invested_value else 0.0
                ),
                "day_pnl": day_pnl,
            },
            "holdings": holdings,
            "positions": positions,
            "read_only": True,
        }
