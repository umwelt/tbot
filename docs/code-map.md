# Code map

Short guided tour. Open files in this order the first time.

```
tradebot/
├── cli.py                 # entry: research | analyze | backtest | paper | status
├── config.py              # load config.yaml
├── __main__.py            # python -m tradebot
│
├── data/
│   ├── yahoo.py           # prices, profile, officers, holders, news
│   └── edgar.py           # CIK map, filings, Form 4, XBRL facts
│
├── research/
│   └── report.py          # assemble + save markdown report
│
├── valuation/
│   └── ratios.py          # multiples + simple_dcf
│
├── signals/
│   └── technicals.py      # SMA, RSI, MACD, ATR, current_read
│
├── backtest/
│   └── engine.py          # SMA-cross, fees, stats, trade log
│
├── broker/
│   ├── base.py            # Order + Broker interface
│   ├── local.py           # SQLite paper (default)
│   ├── alpaca.py          # optional remote paper/live
│   └── __init__.py        # get_broker() factory
│
└── risk/
    └── limits.py          # position_size + live_trading_allowed
```

## Data flow (research)

```
SYMBOL
  → yahoo.get_profile / officers / holders / news
  → edgar.insider_activity / recent_filings / company_facts
  → ratios.ratio_summary + simple_dcf
  → technicals.enrich + current_read
  → reports/SYMBOL_date.md
```

## Data flow (paper)

```
CLI paper
  → get_broker()  # local by default
  → optional risk.position_size
  → broker.submit(Order)
  → LocalPaperBroker: price_fn (Yahoo) → apply slip/fees → update SQLite
```

## Tests

```
tests/
├── conftest.py            # synthetic prices + sample profile
├── test_*.py              # offline unit tests
└── test_network.py        # optional live Yahoo/SEC (@pytest.mark.network)
```

Run:

```bash
pytest -m "not network" -q
pytest -m network -q
```
