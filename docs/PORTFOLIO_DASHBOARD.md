# TradingEdge Portfolio Dashboard

## Current delivery

The India deployment has a read-only Zerodha portfolio vertical slice:

- Authenticated user starts the existing official Kite Connect login flow.
- Zerodha returns a short-lived request token to the backend callback.
- The backend exchanges it for an access token and stores the token encrypted using the existing broker token encryption utility.
- `GET /api/v1/zerodha/status` reports connection state.
- `GET /api/v1/zerodha/portfolio` retrieves account profile, delivery holdings, and net positions from the authenticated user's Zerodha account.
- The React page at `/portfolio` displays account status, invested/current holding value, unrealized P&L, daily movement, holdings, and open positions.
- Portfolio retrieval is read-only and does not create or alter database records.

## Important calculation boundaries

- Holdings value and holdings P&L are calculated from Zerodha's current holding quantities, average prices, last prices, and prior close values.
- Day movement is calculated from current LTP less prior close, multiplied by holding quantity.
- Net positions are displayed separately because delivery holdings and positions must not be blindly added together.
- The dashboard does not claim to show historical portfolio performance. Historical charts require timestamped snapshots and an approved storage/retention design.
- Broker data freshness depends on the broker API and the time the user refreshes the page.

## Broker rollout

Zerodha is the only broker connection implemented in this vertical slice. Upstox, Sharekhan, and US broker connections are explicitly shown as coming soon in the UI; they are not simulated. The adapter/connection framework must be extended and each broker's current official API/authentication capabilities verified before enabling its Connect action.

## Market isolation

The portfolio page uses the deployment's `VITE_APP_MARKET`. The India page only exposes India broker connections. The US deployment must have its own broker adapters, provider credentials, and database; this page does not combine currencies or market portfolios.

## Callback configuration

Set `ZERODHA_POST_LOGIN_REDIRECT_URL` to the frontend portfolio route for each local/deployed India environment, for example `http://localhost:5174/portfolio`. The exact URL must also be registered with the Kite Connect application.

## Safety

- No schema migration or database DDL is introduced.
- No broker order is submitted, modified, or cancelled by this portfolio feature.
- Existing order endpoints are unchanged.
- Live trading remains governed by the existing backend safety configuration.
