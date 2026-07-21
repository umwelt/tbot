# Configuration (`config.yaml`)

All tuning lives in **`config.yaml`** at the project root.  
A clean template is **`config.example.yaml`**.

The app also looks for config next to the package if you run from elsewhere, but **always work from the project root** so paths stay simple.

---

## `data`

| Key | Meaning |
|---|---|
| `edgar_user_agent` | String SEC sees on API calls — use real email |
| `price_period` | Default history window for prices (`2y`, …) |
| `price_interval` | Bar size (`1d` for daily) |

---

## `valuation.dcf`

| Key | Meaning | Math link |
|---|---|---|
| `discount_rate` | Required return / WACC (e.g. 0.09 = 9%) | Discount factor \((1+r)^{-t}\) |
| `terminal_growth` | Growth forever after explicit years | Gordon growth |
| `growth_years` | Explicit projection length | Loop \(t = 1..N\) |

See [math-concepts.md](math-concepts.md#simple-dcf).

---

## `signals`

| Key | Meaning |
|---|---|
| `sma_fast` / `sma_slow` | Moving average windows (days) |
| `rsi_period` | RSI lookback |
| `rsi_oversold` / `rsi_overbought` | Thresholds (classic 30 / 70) |

Used by `analyze`, `research` technicals, and the default backtest rule.

---

## `backtest`

| Key | Meaning |
|---|---|
| `fees_pct` | Commission-like cost per side (e.g. 0.001 = 0.1%) |
| `slippage_pct` | Extra fill friction |
| `initial_cash` | Starting capital for the engine |

Local paper trading **reuses** fees/slippage from here so practice matches the backtest worldview.

---

## `risk`

| Key | Meaning |
|---|---|
| `max_position_pct` | Cap: fraction of equity in one name |
| `risk_per_trade_pct` | Target risk if stop is hit |
| `max_daily_loss_pct` | Reserved for a future kill switch (not enforced yet) |

Auto `--qty 0` on `paper` uses these with ATR-based stop distance.

---

## `broker`

| Key | Meaning |
|---|---|
| `provider` | `local` (default) · `alpaca` · `ibkr` (todo) |
| `local.db_path` | SQLite file for paper ledger |
| `local.initial_cash` | Starting cash for local paper |
| `paper` | Must be `true` for paper mode on real brokers |
| `i_understand_live_trading_risks` | Second live gate |

**Live trading** (real brokers only) requires `paper: false` **and** `i_understand_live_trading_risks: true`. Local broker is always paper.

---

## `reports_dir`

Where markdown reports are written (default `reports`).

---

## Tips

- Change one knob at a time; re-run backtest; write the result down.  
- Don’t “optimize” until the past looks perfect — that’s the overfitting trap.  
- Keep a copy of a known-good config if you experiment a lot.  
