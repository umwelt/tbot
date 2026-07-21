# tradebot

**A learning lab for stocks: research a company → check the math → backtest a simple rule → practice with fake money.**

Built for curious first-year math students (and the adult helping them set it up).  
Real market data. Simulated trades. **No brokerage account required.**

> **Not financial advice.** Markets are noisy. Most “strategies” that look clever in a backtest lose money later. This project is for **learning**, not for getting rich.

---

## What you can do

| Command | What it does |
|---|---|
| `tradebot research AAPL` | Full research report (company, owners, news, valuation, technicals) → `reports/` |
| `tradebot analyze AAPL` | Quick read: trend, RSI, suggested entry / stop / target |
| `tradebot backtest AAPL` | Test a simple moving-average rule on history (with fees) |
| `tradebot paper AAPL --qty 5` | “Buy” with **fake money** (local ledger) |
| `tradebot status` | See cash, equity, open positions |

**Data sources (free):** Yahoo Finance (prices, profile, news) · SEC EDGAR (US filings / fundamentals).  
**Paper trading (default):** local SQLite file `data/paper.db` — no API keys, no signup.

---

## Quick start (any machine)

**Need:** Python **3.10+**, git, internet.

```bash
# 1. Clone (use your real GitHub URL)
git clone <YOUR_REPO_URL> trade-bot
cd trade-bot

# 2. One-shot setup (venv + install + offline tests)
chmod +x scripts/bootstrap.sh
./scripts/bootstrap.sh

# 3. Activate the environment (every new terminal)
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 4. First commands
tradebot analyze AAPL
tradebot research AAPL
tradebot backtest AAPL --period 2y
tradebot status
tradebot paper AAPL --qty 1
tradebot status
```

Manual setup (same result):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -m "not network" -q
```

**Parent helper:** [`docs/for-parents.md`](docs/for-parents.md)  
**Full guide:** [`docs/README.md`](docs/README.md)  
**Math behind the indicators:** [`docs/math-concepts.md`](docs/math-concepts.md)  
**Why this stack (and alternatives):** [`OPTIONS.md`](OPTIONS.md)

---

## Project layout

```
trade-bot/
├── README.md              ← you are here
├── OPTIONS.md             ← architecture choices & alternatives
├── docs/                  ← full student guide
├── config.yaml            ← knobs (SMA windows, fees, risk, paper cash)
├── config.example.yaml    ← clean template
├── scripts/bootstrap.sh   ← fresh-machine setup
├── tradebot/              ← Python package (the app)
│   ├── data/              # Yahoo + SEC EDGAR
│   ├── research/          # markdown reports
│   ├── valuation/         # ratios + simple DCF
│   ├── signals/           # SMA, RSI, MACD, ATR
│   ├── backtest/          # SMA-cross engine
│   ├── broker/            # local paper (default) · alpaca optional
│   ├── risk/              # position sizing
│   └── cli.py
├── tests/                 ← pytest (offline by default)
├── data/                  ← paper.db appears here (not in git)
└── reports/               ← generated reports (not in git)
```

---

## Share / push / pull checklist

This repo is designed so another computer only needs:

1. `git clone` → `./scripts/bootstrap.sh` → `source .venv/bin/activate`
2. Internet for live prices (offline unit tests do **not** need net)

**Never commit:** `.env`, API keys, `.venv/`, `data/paper.db`, personal reports.  
Those are already in `.gitignore`.

```bash
# After you create a GitHub repo (empty, no README):
git remote add origin git@github.com:YOU/trade-bot.git
git push -u origin main
```

On the second machine: `git clone …` and bootstrap again.  
Local paper balances are **per machine** (the SQLite file is not shared on purpose).

---

## Safety rules (read once)

1. Default mode is **paper** (fake money). Keep it that way for a long time.
2. Live trading (if ever) needs **two** deliberate config flags + real keys + CLI confirm.
3. Free data can be delayed or incomplete. Treat numbers as “interesting,” not “truth.”
4. Change `data.edgar_user_agent` in `config.yaml` to a real contact email (SEC policy).

---

## License

MIT — see [`LICENSE`](LICENSE). Use it to learn and teach.
