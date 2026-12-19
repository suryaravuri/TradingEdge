import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Divider,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import LinkIcon from "@mui/icons-material/Link";
import LinkOffIcon from "@mui/icons-material/LinkOff";
import apiClient from "../api/client";
import { APP_MARKET } from "../config/appMarket";

type Holding = {
  symbol: string;
  exchange: string;
  quantity: number;
  average_price: number;
  last_price: number;
  invested_value: number;
  current_value: number;
  pnl: number;
  day_change: number;
  day_change_percent: number;
};

type Position = {
  symbol: string;
  exchange: string;
  product: string;
  quantity: number;
  average_price: number;
  last_price: number;
  pnl: number;
  day_pnl: number;
};

type Portfolio = {
  market: string;
  broker: string;
  account: { account_id: string; account_name: string | null };
  currency: string;
  synced_at: string;
  token_expires_at: string;
  summary: {
    holdings_count: number;
    positions_count: number;
    invested_value: number;
    current_value: number;
    total_pnl: number;
    total_pnl_percent: number;
    day_pnl: number;
  };
  holdings: Holding[];
  positions: Position[];
  read_only: boolean;
};

type BrokerStatus = {
  connected: boolean;
  kite_user_id?: string | null;
  kite_user_name?: string | null;
  expires_at?: string | null;
};

const money = (value: number, currency = "INR") =>
  new Intl.NumberFormat(undefined, {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(value);

const percent = (value: number) => `${value >= 0 ? "+" : ""}${value.toFixed(2)}%`;

function TrendChip({ value }: { value: number }) {
  const label = value > 0 ? "UP" : value < 0 ? "DOWN" : "FLAT";
  return <Chip size="small" color={value > 0 ? "success" : value < 0 ? "error" : "default"} label={label} />;
}

function MetricCard({ title, value, detail, positive }: {
  title: string; value: string; detail?: string; positive?: boolean;
}) {
  return (
    <Card variant="outlined" sx={{ flex: 1, minWidth: 190 }}>
      <CardContent>
        <Typography color="text.secondary" variant="body2">{title}</Typography>
        <Typography variant="h5" sx={{ fontWeight: 750, mt: 1 }}>{value}</Typography>
        {detail && (
          <Typography variant="body2" sx={{ mt: 0.5 }} color={positive === undefined ? "text.secondary" : positive ? "success.main" : "error.main"}>
            {detail}
          </Typography>
        )}
      </CardContent>
    </Card>
  );
}

export default function PortfolioDashboardPage() {
  const [status, setStatus] = useState<BrokerStatus | null>(null);
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const supportedMarket = APP_MARKET === "IN";

  const load = useCallback(async () => {
    if (!supportedMarket) {
      setLoading(false);
      setPortfolio(null);
      setStatus(null);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const statusResponse = await apiClient.get<BrokerStatus>("/zerodha/status");
      setStatus(statusResponse.data);
      if (statusResponse.data.connected) {
        const portfolioResponse = await apiClient.get<Portfolio>("/zerodha/portfolio");
        setPortfolio(portfolioResponse.data);
      } else {
        setPortfolio(null);
      }
    } catch (e: unknown) {
      const message = e instanceof Error ? e.message : "Unable to load broker portfolio.";
      setError(message);
    } finally {
      setLoading(false);
    }
  }, [supportedMarket]);

  useEffect(() => {
    void load();
    const params = new URLSearchParams(window.location.search);
    const connectionResult = params.get("zerodha");
    if (connectionResult === "connected") setNotice("Zerodha account connected successfully.");
    if (connectionResult === "failed") setError("Zerodha authorization did not complete. Please try again.");
    if (connectionResult) {
      params.delete("zerodha");
      const query = params.toString();
      window.history.replaceState({}, "", query ? `${window.location.pathname}?${query}` : window.location.pathname);
    }
  }, [load]);

  const connect = async () => {
    setBusy(true);
    setError(null);
    try {
      const response = await apiClient.get<{ login_url: string }>("/zerodha/login-url");
      window.location.assign(response.data.login_url);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Unable to start Zerodha authorization.");
      setBusy(false);
    }
  };

  const disconnect = async () => {
    setBusy(true);
    setError(null);
    try {
      await apiClient.post("/zerodha/disconnect");
      setPortfolio(null);
      setStatus({ connected: false });
      setNotice("Zerodha connection removed from TradingEdge.");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Unable to disconnect Zerodha.");
    } finally {
      setBusy(false);
    }
  };

  const holdings = useMemo(() => portfolio?.holdings ?? [], [portfolio]);
  const positions = useMemo(() => portfolio?.positions ?? [], [portfolio]);

  if (!supportedMarket) {
    return (
      <Box sx={{ p: { xs: 2, md: 4 } }}>
        <Typography variant="h4" fontWeight={750}>Portfolio</Typography>
        <Alert severity="info" sx={{ mt: 2 }}>
          This deployment is configured for the US market. India broker connections and portfolios are intentionally unavailable here.
          US broker adapters will be enabled in the US environment.
        </Alert>
      </Box>
    );
  }

  return (
    <Box sx={{ p: { xs: 2, md: 4 }, maxWidth: 1500, mx: "auto" }}>
      <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" alignItems={{ xs: "flex-start", md: "center" }} spacing={2} sx={{ mb: 3 }}>
        <Box>
          <Typography variant="h4" fontWeight={800}>Portfolio Overview</Typography>
          <Typography color="text.secondary">India market · Consolidated account view · Read-only monitoring</Typography>
        </Box>
        <Stack direction="row" spacing={1}>
          <Button variant="outlined" startIcon={<RefreshIcon />} onClick={() => void load()} disabled={loading || busy}>Refresh</Button>
          {!status?.connected ? (
            <Button variant="contained" startIcon={<LinkIcon />} onClick={() => void connect()} disabled={busy || loading}>Connect Zerodha</Button>
          ) : (
            <Button color="inherit" variant="outlined" startIcon={<LinkOffIcon />} onClick={() => void disconnect()} disabled={busy}>Disconnect</Button>
          )}
        </Stack>
      </Stack>

      {notice && <Alert severity="success" sx={{ mb: 2 }} onClose={() => setNotice(null)}>{notice}</Alert>}
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Paper variant="outlined" sx={{ p: 2.5, mb: 3 }}>
        <Stack direction={{ xs: "column", sm: "row" }} alignItems={{ xs: "flex-start", sm: "center" }} justifyContent="space-between" spacing={2}>
          <Box>
            <Typography fontWeight={750}>Broker connections</Typography>
            <Typography variant="body2" color="text.secondary">Connect each broker using its official authorization page.</Typography>
          </Box>
          <Stack direction="row" spacing={1} flexWrap="wrap">
            <Chip label={status?.connected ? "Zerodha · Connected" : "Zerodha · Not connected"} color={status?.connected ? "success" : "default"} />
            <Chip label="Upstox · Coming soon" variant="outlined" />
            <Chip label="Sharekhan · Coming soon" variant="outlined" />
          </Stack>
        </Stack>
        {status?.connected && (
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Account: {status.kite_user_name || status.kite_user_id || "Zerodha account"} · Token expiry: {status.expires_at ? new Date(status.expires_at).toLocaleString() : "Not available"}
          </Typography>
        )}
      </Paper>

      {loading ? (
        <Stack alignItems="center" spacing={2} sx={{ py: 10 }}><CircularProgress /><Typography color="text.secondary">Loading portfolio...</Typography></Stack>
      ) : !portfolio ? (
        <Paper variant="outlined" sx={{ p: { xs: 3, md: 5 }, textAlign: "center" }}>
          <Typography variant="h6" fontWeight={700}>Connect a broker to view your portfolio</Typography>
          <Typography color="text.secondary" sx={{ mt: 1, mb: 2 }}>Your broker credentials are entered only on the broker's official login page. TradingEdge stores the returned access token encrypted.</Typography>
          <Button variant="contained" startIcon={<LinkIcon />} onClick={() => void connect()} disabled={busy}>Connect Zerodha</Button>
        </Paper>
      ) : (
        <>
          <Stack direction={{ xs: "column", sm: "row" }} flexWrap="wrap" spacing={2} sx={{ mb: 3 }}>
            <MetricCard title="Current holdings value" value={money(portfolio.summary.current_value)} detail={`${portfolio.summary.holdings_count} holdings`} />
            <MetricCard title="Invested value" value={money(portfolio.summary.invested_value)} />
            <MetricCard title="Overall unrealized P&L" value={money(portfolio.summary.total_pnl)} detail={percent(portfolio.summary.total_pnl_percent)} positive={portfolio.summary.total_pnl >= 0} />
            <MetricCard title="Today's change" value={money(portfolio.summary.day_pnl)} detail={portfolio.summary.day_pnl >= 0 ? "Positive day movement" : "Negative day movement"} positive={portfolio.summary.day_pnl >= 0} />
          </Stack>

          <Paper variant="outlined" sx={{ mb: 3, overflow: "hidden" }}>
            <Box sx={{ p: 2.5 }}>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Typography variant="h6" fontWeight={750}>Holdings</Typography>
                <TrendChip value={portfolio.summary.day_pnl} />
              </Stack>
              <Typography variant="body2" color="text.secondary">Broker-reported holdings with current valuation and daily movement.</Typography>
            </Box>
            <Divider />
            <Box sx={{ overflowX: "auto" }}>
              <Table size="small">
                <TableHead><TableRow>
                  <TableCell>Symbol</TableCell><TableCell>Exchange</TableCell><TableCell align="right">Qty</TableCell>
                  <TableCell align="right">Avg. price</TableCell><TableCell align="right">LTP</TableCell>
                  <TableCell align="right">Current value</TableCell><TableCell align="right">P&L</TableCell><TableCell>Day trend</TableCell>
                </TableRow></TableHead>
                <TableBody>
                  {holdings.map((row) => (
                    <TableRow key={`${row.exchange}-${row.symbol}`} hover>
                      <TableCell sx={{ fontWeight: 700 }}>{row.symbol}</TableCell><TableCell>{row.exchange}</TableCell>
                      <TableCell align="right">{row.quantity}</TableCell><TableCell align="right">{money(row.average_price)}</TableCell>
                      <TableCell align="right">{money(row.last_price)}</TableCell><TableCell align="right">{money(row.current_value)}</TableCell>
                      <TableCell align="right" sx={{ color: row.pnl >= 0 ? "success.main" : "error.main", fontWeight: 700 }}>{money(row.pnl)}</TableCell>
                      <TableCell><Stack direction="row" spacing={1} alignItems="center"><TrendChip value={row.day_change} /><Typography variant="caption">{percent(row.day_change_percent)}</Typography></Stack></TableCell>
                    </TableRow>
                  ))}
                  {holdings.length === 0 && <TableRow><TableCell colSpan={8} align="center">No delivery holdings were returned by Zerodha.</TableCell></TableRow>}
                </TableBody>
              </Table>
            </Box>
          </Paper>

          <Paper variant="outlined" sx={{ mb: 3, overflow: "hidden" }}>
            <Box sx={{ p: 2.5 }}>
              <Typography variant="h6" fontWeight={750}>Open positions</Typography>
              <Typography variant="body2" color="text.secondary">Net positions reported by Zerodha. These are shown separately to avoid double-counting delivery holdings.</Typography>
            </Box>
            <Divider />
            <Box sx={{ overflowX: "auto" }}>
              <Table size="small">
                <TableHead><TableRow><TableCell>Symbol</TableCell><TableCell>Exchange</TableCell><TableCell>Product</TableCell><TableCell align="right">Qty</TableCell><TableCell align="right">Avg. price</TableCell><TableCell align="right">LTP</TableCell><TableCell align="right">P&L</TableCell></TableRow></TableHead>
                <TableBody>
                  {positions.map((row, index) => <TableRow key={`${row.exchange}-${row.symbol}-${row.product}-${index}`} hover>
                    <TableCell sx={{ fontWeight: 700 }}>{row.symbol}</TableCell><TableCell>{row.exchange}</TableCell><TableCell>{row.product}</TableCell>
                    <TableCell align="right">{row.quantity}</TableCell><TableCell align="right">{money(row.average_price)}</TableCell><TableCell align="right">{money(row.last_price)}</TableCell>
                    <TableCell align="right" sx={{ color: row.pnl >= 0 ? "success.main" : "error.main", fontWeight: 700 }}>{money(row.pnl)}</TableCell>
                  </TableRow>)}
                  {positions.length === 0 && <TableRow><TableCell colSpan={7} align="center">No open net positions.</TableCell></TableRow>}
                </TableBody>
              </Table>
            </Box>
          </Paper>

          <Alert severity="info">
            Last synchronized: {new Date(portfolio.synced_at).toLocaleString()}. Portfolio values are fetched live from Zerodha when you refresh. This dashboard is read-only; it does not place or modify orders. Historical portfolio trend charts will require a separately approved snapshot feature.
          </Alert>
        </>
      )}
    </Box>
  );
}
