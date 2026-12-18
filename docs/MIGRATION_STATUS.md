# Migration status

## Target and source repositories

- Target: `suryaravuri/TradingEdge`
- Primary source: `suryaravuri/stock-market-app-india`
- Research source: `suryaravuri/market_live_repository`
- Working branch: `migration/initial-consolidation`

The two source repositories have not been modified.

## Migrated so far

- FastAPI entry points and core configuration/database/security modules.
- Selected auth, market, indicator, watchlist, and Zerodha services and API routes.
- Selected stock, candle, user, and watchlist models.
- Technical indicator implementations (EMA, RSI, MACD, ATR, VWAP).
- Zerodha Kite adapter, token encryption, broker account repository, and order safety rules.
- Alembic environment and initial schema revisions.
- React/Vite project manifests, application entry point, shared contexts, styles, and selected stock/market/watchlist pages and services.
- Selected independent research modules for indicators, support/resistance zones, structure, forecast scenarios, and forecast evaluation.

## Not yet complete

- The complete source repositories have not been copied. The primary repository contains substantially more files than the selected migration set.
- Backend imports and package structure have not yet been validated end-to-end. Some dependent modules and routers are still missing.
- The full Alembic revision chain has not yet been migrated.
- The complete React page/component/service/type tree and all required static assets have not yet been migrated.
- Research module dependencies and data contracts have not yet been reconciled with the FastAPI app.
- Tenant isolation, multi-broker abstraction, licensed data-provider integrations, subscriptions, and compliance workflows remain architecture work.
- No automated tests, frontend build, backend startup, or database migration has been run against this combined repository.

## Explicit exclusions

- Local databases, generated market datasets, CSV evidence archives, reports, media, ZIP archives, IDE metadata, and runtime output.
- Futures/options workflows for the initial cash-equity release.
- Research code that assumes US-only symbols/feeds or writes directly into local data folders, unless it is adapted and validated first.
- Any credentials or secrets.

## Known review items

1. The research forecast scenario score is documented by its source project as heuristic and not calibrated. Do not market it as a probability.
2. Review the RSI edge cases in the research indicator implementation before using it in production.
3. Structure pivots that require future confirming candles must not be presented as known in real time before those candles close.
4. The source Zerodha order service includes real-order paths. Keep live order submission disabled while the product is being consolidated and until broker, regulatory, and operational approvals are complete.
5. The source application is not yet tenant-aware. Add and test tenant-level authorization before serving multiple customers.
6. Broker API access and market-data redistribution rights are distinct. Obtain appropriate data-provider permissions before displaying market data to customers.

## Next steps

1. Complete source dependency and import mapping.
2. Migrate the remaining required API, model, repository, schema, service, UI, and test files in controlled batches.
3. Reconcile duplicate indicator and structure implementations and add golden-data tests.
4. Add tenant isolation, provider provenance, broker adapter interfaces, audit trails, and feature flags.
5. Run backend unit/integration tests, frontend type-check/build, Alembic migration checks, secret scanning, and dependency/security review.
6. Only then open a pull request for review and decide whether to merge into `main`.
