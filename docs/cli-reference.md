# CLI reference

All commands assume the venv is active (`source .venv/bin/activate`).

```bash
tradebot --help
tradebot <command> --help
```

---

## `tradebot research SYMBOL`

Builds a markdown research report and writes it to `reports/SYMBOL_YYYY-MM-DD.md`.

**Includes (when data available):**

- Company profile & summary  
- Leadership  
- Ownership + SEC Form 4 / filings (US)  
- News  
- XBRL fundamentals trend (US)  
- Valuation ratios + simple DCF  
- Technical stance  

**Example:**

```bash
tradebot research AAPL
tradebot research NVDA
tradebot research SAP.DE
```

**Needs:** internet.

---

## `tradebot analyze SYMBOL`

Quick technical table: close, trend, momentum, RSI, stance, ATR-based levels.

```bash
tradebot analyze AAPL
```

**Needs:** internet (Yahoo prices).

---

## `tradebot backtest SYMBOL [--period PERIOD]`

Runs the long-only SMA-cross strategy (with RSI filter), fees, and slippage. Compares to buy & hold.

| Option | Default | Examples |
|---|---|---|
| `--period` | `5y` | `1y`, `2y`, `5y`, `max` |

```bash
tradebot backtest AAPL
tradebot backtest AAPL --period 2y
tradebot backtest MSFT --period max
```

**Needs:** internet.

---

## `tradebot paper SYMBOL [--side buy|sell] [--qty N]`

Simulated order via the configured broker (default: **local** SQLite).

| Option | Default | Meaning |
|---|---|---|
| `--side` | `buy` | `buy` or `sell` |
| `--qty` | `0` | `0` = auto-size from risk config + ATR stop |

```bash
tradebot paper AAPL --qty 5
tradebot paper AAPL --qty 2 --side sell
tradebot paper AAPL            # auto size (uses analyze-style levels)
```

Local fills use last Yahoo close ± slippage, plus fees from `config.yaml`.

**Needs:** internet for fill price (local broker).

---

## `tradebot status`

Shows paper account mode, equity, cash, buying power, positions, and ledger path.

```bash
tradebot status
```

---

## Exit codes

- `0` — success  
- non-zero — missing data, risk size 0, insufficient cash/shares, bad config, etc.  

Read the red/error message; see [troubleshooting.md](troubleshooting.md).
