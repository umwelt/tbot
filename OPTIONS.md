# Options & architecture

Who this is for: someone who wants to understand **why** tradebot is built this way, and what other stacks exist if you grow out of it.

The **short version:** we chose a small custom Python pipeline (free data + simple math + local paper trading) so a first-year math student can read every line and run it on a laptop with no brokerage signup.

---

## 1. Goal

```
symbol → research → valuation + signals → backtest → paper trades → (much later) live
```

Constraints for this project:

- Free data first  
- Open-source tools  
- Strong CLI  
- Fake money before real money  
- Code a student can open and understand  
- Works after `git clone` on another machine  

---

## 2. What we actually shipped (now)

| Layer | Choice | Why |
|---|---|---|
| Prices / profile / news | **yfinance** (Yahoo) | Free, US + EU tickers (`SAP.DE`, `ASML.AS`, …) |
| US filings / XBRL | **SEC EDGAR** APIs | Official, free, no API key |
| Indicators | **pandas** (SMA, RSI, MACD, ATR) | Pure math, no TA-Lib binary |
| Valuation | Ratios + simple FCF **DCF** | Matches first-year discounting / series |
| Backtest | Built-in long-only **SMA cross** | Honest fees + slippage, zero heavy deps |
| Paper trades | **Local SQLite** ledger | No signup (Alpaca registration is optional and flaky) |
| CLI | **Typer** + Rich | `tradebot research|analyze|backtest|paper|status` |
| Config | `config.yaml` | All knobs in one place |

Optional (not required to start):

- `pip install -e ".[broker]"` → Alpaca adapter if keys ever work  
- `pip install -e ".[backtest]"` → vectorbt (for later parameter sweeps)  
- `pip install -e ".[dashboard]"` → Streamlit (roadmap)  

---

## 3. Data layer alternatives

| Source | Gives you | Cost | Notes |
|---|---|---|---|
| **yfinance** *(we use)* | Prices, basics, holders, news | Free | Unofficial; can break occasionally |
| **SEC EDGAR** *(we use)* | Filings, Form 4, XBRL facts | Free | US-listed only; needs User-Agent email |
| OpenBB | One API over many providers | Free core | Powerful; heavier for a first project |
| Finnhub / FMP / Alpha Vantage | Fundamentals, sentiment | Free tiers | Rate limits, keys |
| FRED | Macro (rates, inflation) | Free | Nice later for valuation context |
| CCXT | Crypto OHLCV | Free | Different universe |

**EU note:** prices work via Yahoo suffixes. Ownership/filing depth for European names is weaker than US EDGAR.

---

## 4. Backtesting alternatives

| Engine | Best at | Trade-off |
|---|---|---|
| **Our engine** *(we use)* | Learning; one clear strategy | Not for huge parameter grids |
| vectorbt | Thousands of combos fast | Research tool; less “realistic” fills |
| backtrader | Event-driven strategies | Aging codebase |
| NautilusTrader | Production-grade, backtest≈live | Steep learning curve |
| Freqtrade | Full crypto bot lifecycle | Crypto only |

---

## 5. Paper → live alternatives

| Venue | Paper | Live path | Markets | Signup |
|---|---|---|---|---|
| **Local SQLite** *(default)* | Yes | n/a (sim only) | Any symbol Yahoo knows | **None** |
| Alpaca | Yes | Same API + keys | US stocks/ETFs, crypto | Free account (can break) |
| Interactive Brokers | Yes (~$1M paper) | Same API | US + **Europe** | Heavier setup (TWS/Gateway) |
| Freqtrade dry-run | Yes | `dry_run: false` | Crypto | Exchange keys |

**Rule we keep:** promote to real money only after long paper results you understand — not after a good weekend backtest.

---

## 6. Stack options (big picture)

### Option A — Custom pipeline *(this repo)*  
yfinance + EDGAR + pandas signals + local paper (+ optional Alpaca/IBKR later).  
**Pros:** readable, free, portable. **Cons:** you maintain the glue.

### Option B — Freqtrade  
Best if the interest is **crypto bots**, not company research.

### Option C — QuantConnect LEAN / NautilusTrader  
Institutional-grade later. Research (owners, DCF, reports) still custom.

**Recommendation for school + home:** stay on **Option A** until the math and process feel natural.

---

## 7. Pipeline (as implemented)

```
tradebot research SYMBOL
  → yahoo profile, officers, holders, news
  → edgar insiders + filings + XBRL trends (US)
  → valuation ratios + simple DCF
  → technical enrich + stance
  → reports/SYMBOL_YYYY-MM-DD.md

tradebot analyze SYMBOL
  → prices → SMA/RSI/MACD/ATR → stance + levels

tradebot backtest SYMBOL
  → long when fast SMA > slow SMA and RSI not overbought
  → fees + slippage → vs buy & hold

tradebot paper / status
  → LocalPaperBroker (data/paper.db) fills at last close ± costs
```

---

## 8. Suggested learning order (student)

1. `analyze` a few names — read stance, RSI, stop/target  
2. `research` one company — read the markdown report  
3. `backtest` the same name — compare strategy vs buy & hold  
4. Change `sma_fast` / `sma_slow` in `config.yaml` — re-backtest (overfitting lesson!)  
5. `paper` small sizes — keep a notebook of why you traded  
6. Open `tradebot/signals/technicals.py` and `valuation/ratios.py` — match formulas to `docs/math-concepts.md`  
7. Only much later: real broker APIs  

---

## 9. Honest warnings

- Free data is delayed and imperfect.  
- Backtest overfitting is the #1 killer of “clever” rules.  
- Past returns ≠ future returns.  
- Nothing here is financial advice.  

---

## 10. Sources / further reading

- [Yahoo Finance via yfinance](https://github.com/ranaroussi/yfinance)  
- [SEC EDGAR developer info](https://www.sec.gov/developer)  
- [OpenBB](https://openbb.co/)  
- [Alpaca paper trading](https://docs.alpaca.markets/)  
- [Interactive Brokers API](https://www.interactivebrokers.com/en/trading/ib-api.php)  
- [Freqtrade](https://www.freqtrade.io/)  
