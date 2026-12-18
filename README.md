# TradingEdge

TradingEdge is an India-focused equity research and portfolio platform. The initial product direction is cash equities and delivery holdings, with explainable technical analysis, candlestick structure, market sentiment, institutional and promoter activity, and market news.

## Product principles

- Start with Indian cash equities; defer F&O.
- Support multiple broker integrations through isolated adapters.
- Separate market-data entitlements from broker account connectivity. A broker API connection does not grant redistribution rights for market data.
- Keep real-money order execution disabled until broker partnership, compliance, authorization, and operational controls are approved.
- Present research signals as explainable analysis, not guaranteed returns or calibrated probabilities unless validated.
- Protect customer data with tenant-aware authorization, audit trails, and encrypted credentials.

## Consolidation sources

- [stock-market-app-india](https://github.com/suryaravuri/stock-market-app-india) — primary FastAPI/Python backend and React/TypeScript frontend.
- [market_live_repository](https://github.com/suryaravuri/market_live_repository) — research, market-structure, scanner, and commentary experiments.

The source repositories remain unchanged. Selected files are being copied into this repository on `migration/initial-consolidation`. This is a staged source migration, not yet a fully integrated or production-ready merge.

## Repository layout

- `apps/api/` — migrated FastAPI backend, services, models, broker adapter, and Alembic setup.
- `apps/web/` — migrated React + TypeScript frontend foundation and selected pages/services.
- `research/market_live/` — selected research indicator, market-structure, and forecast evaluation modules.
- `docs/` — source notes, migration status, and architecture decisions.
- `infra/` — Docker configuration and deployment assets.

## Development status

See [Migration status](docs/MIGRATION_STATUS.md) before running the application. Some source dependencies, API routes, database revisions, frontend components, and research modules are not yet migrated. Build/test validation has not yet been run against this combined layout.

## Security

Never commit API keys, access tokens, passwords, private keys, customer records, broker credentials, or production configuration. Use environment variables and sanitized `.env.example` files. If a credential is exposed, rotate it; deleting it from a later commit does not invalidate it.
