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

This repository consolidates selected work from:

- [stock-market-app-india](https://github.com/suryaravuri/stock-market-app-india) — primary FastAPI/Python backend and React/TypeScript frontend.
- [market_live_repository](https://github.com/suryaravuri/market_live_repository) — research, market-structure, scanner, and commentary experiments.

The source repositories are retained unchanged. The first migration is being prepared on a dedicated review branch. Source code will be selectively integrated; generated datasets, local databases, media, IDE metadata, secrets, and unrelated artifacts are not part of the product migration.

## Target architecture

```text
apps/
  api/       FastAPI application and domain modules
  web/       React + TypeScript application
workers/     market-data, scanner, news, scheduled jobs
migrations/  database schema migrations
tests/       unit, integration, analytics, and security tests
docs/        architecture, migration, API, and compliance notes
infra/       local development and deployment assets
```

The initial consolidation will preserve the existing application structure where necessary, then refactor incrementally into these domain boundaries:

- Identity, tenants, users, and subscriptions
- Instruments, symbols, and market data
- Indicators, candlestick patterns, market structure, scanners, and backtesting
- Stock intelligence, institutional activity, promoter/insider disclosures, and news
- Watchlists, portfolio, and risk
- Broker adapters, paper trading, audit, and compliance

## Development status

This repository is at the consolidation stage. Do not assume that migrated modules are production-ready until their dependencies, tests, security boundaries, data rights, and live-market behavior have been reviewed.

## Security

Never commit API keys, access tokens, passwords, private keys, customer records, broker credentials, or production configuration. Use environment variables and sanitized `.env.example` files. Report exposed credentials immediately and rotate them; removing a secret from a later commit does not invalidate the exposed credential.
