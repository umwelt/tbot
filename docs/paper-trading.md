# Paper trading (fake money)

## Default: local ledger

| Item | Value |
|---|---|
| Provider | `local` |
| Config | `broker.provider: local` |
| Database | `data/paper.db` (created on first use) |
| Starting cash | `broker.local.initial_cash` (default 100 000) |
| Fill price | Last Yahoo daily close |
| Costs | `backtest.fees_pct` + `backtest.slippage_pct` |

No API keys. No brokerage signup. Works offline **except** for fetching the fill price.

### Commands

```bash
tradebot status
tradebot paper AAPL --qty 5
tradebot paper AAPL --qty 2 --side sell
tradebot paper MSFT            # qty auto-sized from risk + ATR stop
tradebot status
```

### Reset your fake account

```bash
rm data/paper.db
tradebot status    # new 100k account
```

Or in Python:

```python
from tradebot.broker.local import LocalPaperBroker
LocalPaperBroker().reset()
```

### What “equity” means here

\[
\text{equity} \approx \text{cash} + \sum_i q_i \cdot P_i^{\text{last}}
\]

Unrealized P&amp;L% uses average entry vs last price.

---

## Optional: Alpaca

Only if you want a third-party paper API and registration works for you.

1. `pip install -e ".[broker]"`  
2. Set keys (see `.env.example`)  
3. In `config.yaml`: `broker.provider: alpaca`  
4. Keep `broker.paper: true`  

Local is enough for the student path.

---

## Journal idea (highly recommended)

After each paper trade, write 3 lines:

1. Why this symbol?  
2. What would prove me wrong (stop / thesis break)?  
3. What did the backtest say about *this* rule — not about this feeling?  

That’s how paper turns into skill.
