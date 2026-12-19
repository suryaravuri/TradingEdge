from sqlalchemy import Integer, UniqueConstraint

from app.core.database import Base
from app.models.user import AppUser
from app.models.stock import Stock
from app.models.market_candle import MarketCandle
from app.models.watchlist import Watchlist, WatchlistStock
from app.models.zerodha import ZerodhaOrder, ZerodhaSession, ZerodhaTrade


def test_zerodha_tables_registered():
    expected = {
        "zerodha_session",
        "zerodha_order",
        "zerodha_trade",
    }
    assert expected.issubset(Base.metadata.tables.keys())


def test_zerodha_user_foreign_keys():
    for table_name in ("zerodha_session", "zerodha_order", "zerodha_trade"):
        table = Base.metadata.tables[table_name]
        user_id = table.c.user_id
        assert isinstance(user_id.type, Integer)
        assert any(
            fk.target_fullname == "app_user.id" and fk.ondelete == "CASCADE"
            for fk in user_id.foreign_keys
        )


def test_zerodha_trade_unique_constraint():
    table = Base.metadata.tables["zerodha_trade"]
    unique_constraints = [
        constraint
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    ]
    assert any(
        constraint.name == "uq_zerodha_trade_user_trade"
        and {column.name for column in constraint.columns} == {"user_id", "kite_trade_id"}
        for constraint in unique_constraints
    )


def test_zerodha_required_indexes():
    expected_indexes = {
        "zerodha_session": {"ix_zerodha_session_user_id"},
        "zerodha_order": {
            "ix_zerodha_order_user_id",
            "ix_zerodha_order_status",
            "ix_zerodha_order_kite_order_id",
            "ix_zerodha_order_tradingsymbol",
            "ix_zerodha_order_created_at",
        },
        "zerodha_trade": {
            "ix_zerodha_trade_user_id",
            "ix_zerodha_trade_kite_order_id",
            "ix_zerodha_trade_tradingsymbol",
            "ix_zerodha_trade_fill_time",
        },
    }
    for table_name, expected in expected_indexes.items():
        actual = {index.name for index in Base.metadata.tables[table_name].indexes}
        assert expected.issubset(actual)


def test_zerodha_session_user_index_is_unique():
    table = Base.metadata.tables["zerodha_session"]
    index = next(
        index for index in table.indexes
        if index.name == "ix_zerodha_session_user_id"
    )
    assert index.unique is True
