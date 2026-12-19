from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.v1.auth import router as auth_router
from app.api.v1.indicators import router as indicators_router
from app.api.v1.market import router as market_router
from app.api.v1.stocks import router as stocks_router
from app.api.v1.watchlists import router as watchlists_router
from app.api.v1.watchlist_stocks import router as watchlist_stocks_router
from app.core.config import settings
from app.core.database import engine


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initial TradingEdge API surface: authentication, stock master, watchlists,
# market candles, technical indicators, and India broker connectivity.
# Legacy automation, derivatives, backtests, alerts, diagnostics, and scanners
# remain out of the runtime until their complete dependency sets are migrated.
for router in (
    auth_router,
    stocks_router,
    watchlists_router,
    watchlist_stocks_router,
    market_router,
    indicators_router,
):
    app.include_router(router, prefix="/api/v1")

if settings.app_market.strip().upper() in ("IN", "ALL"):
    from app.api.v1.zerodha import router as zerodha_router

    app.include_router(zerodha_router, prefix="/api/v1")


@app.get("/health")
def health():
    return {
        "status": "UP",
        "application": settings.app_name,
        "version": settings.app_version,
        "market": settings.app_market,
    }


@app.get("/health/database")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {
            "status": "UP",
            "database": "PostgreSQL",
        }
    except Exception:
        return {
            "status": "DOWN",
            "database": "PostgreSQL",
        }
