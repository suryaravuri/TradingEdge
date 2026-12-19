# Migration status

## Target and source repositories

- Target: \`suryaravuri/TradingEdge\`
- Primary source: \`suryaravuri/stock-market-app-india\`
- Research source: \`suryaravuri/market_live_repository\`
- Active migration branch: \`migration/initial-consolidation\`

The source repositories remain unchanged. Migration work is performed on the TradingEdge migration branch and is not yet merged to \`main\`.

## Migrated in the current backend batch

- Core authentication dependency and API login endpoints.
- Stock master schemas, service, and repository.
- Watchlist schemas, service, repository, and watchlist-stock routes.
- Market session/calendar helpers and market selection helpers.
- Indicator response schema and indicator package exports.
- Market candle repository and Alpaca historical-data adapter.
- Zerodha API router, request schema, model, authentication dependency, and statistics/P&L dependencies.
- FIFO P&L helper.
- Alembic environment imports for the currently migrated SQLAlchemy models.
- The 21 migration scripts present in the committed India source repository. Together with the three already present, the TradingEdge branch currently contains 24 revision files.
- Audit and unit tests for application import, Zerodha metadata, and Zerodha order rules.

## Runtime API scope

The TradingEdge \`app.main\` currently registers only the migrated API surface:

- Authentication.
- Stocks.
- Watchlists and watchlist-stock membership.
- Market bars and market synchronization.
- Technical indicators.
- Zerodha routes when \`APP_MARKET=IN\` or \`APP_MARKET=ALL\`.

Legacy automation, derivatives, backtests, alerts, diagnostics, scanners, and advanced position-monitoring routes are intentionally not registered until their complete dependencies are migrated and tested.

Market synchronization currently returns \`position_monitoring: null\`. The persistent position-monitoring subsystem remains deferred; it was not copied as a partial dependency tree.

## Validation status

- Tests have been added to \`apps/api/tests\`.
- The GitHub migration commit has not been executed in a local Python environment. Run the test suite and application import check after checking out this branch.
- No Alembic migration has been run against any database.
- No live broker API action or live order has been executed.

## Migration-history reconciliation

The committed \`stock-market-app-india\` source currently contains 24 Alembic revision files, all of which are now present in TradingEdge. The earlier local workspace audit also mentioned an additional \`b8d2e6f1a940_user_settings.py\` revision. That file is not present in the committed GitHub source tree used for this batch, so it has not been recreated or added. Reconcile its provenance and parent revision before any future Alembic operation.

## Remaining work

1. Check out this branch locally and validate all imports and tests.
2. Compare the restored Alembic history with the local original history and resolve the extra local-only revision if it is still authoritative.
3. Complete live PostgreSQL schema comparison without running DDL.
4. Migrate and reconcile advanced analysis, scanner, portfolio-monitoring, backtest, and diagnostics dependencies in separate feature batches.
5. Add explicit tenant isolation and multi-broker abstractions before serving multiple customers.
6. Complete data-provider licensing, audit, compliance, and operational controls before enabling real-money order execution.

## Safety requirements

- Keep \`LIVE_TRADING_ENABLED=false\`, \`ZERODHA_TRADING_ENABLED=false\`, and \`ZERODHA_DRY_RUN=true\` during migration and validation.
- Do not run \`alembic upgrade\`, \`alembic stamp\`, or DDL against either existing database without a separate reviewed plan.
- Never commit \`.env\`, credentials, access tokens, customer data, or private keys.
