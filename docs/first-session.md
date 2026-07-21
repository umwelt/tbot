# First session (student)

Time: **30–45 minutes**. Have a notebook (paper or digital).

## 0. Activate

```bash
cd trade-bot
source .venv/bin/activate   # Windows: .venv\Scripts\activate
tradebot --help
```

## 1. Analyze one familiar company

```bash
tradebot analyze AAPL
```

Write down:

- close price  
- trend (uptrend / downtrend)  
- RSI number + state  
- stance  
- suggested stop and target  

**Question:** Is the stop below or above the entry for a long idea? Why?

## 2. Full research report

```bash
tradebot research AAPL
```

Open the file under `reports/AAPL_YYYY-MM-DD.md`.

Skim:

- What does the company do (in one sentence of your own words)?  
- Any valuation multiples that look extreme vs peers you know?  
- Does the simple DCF say “cheap” or “expensive” vs price? (It’s a toy model!)  
- Does the technical section match what `analyze` said?  

## 3. Backtest the built-in rule

```bash
tradebot backtest AAPL --period 5y
```

Write:

| Metric | Value |
|---|---|
| Strategy total return | |
| Buy & hold return | |
| Max drawdown | |
| Number of trades | |
| Sharpe | |

**Question:** Did the rule beat buy & hold *after fees*? If yes, does that mean it will next year? (**No.**)

## 4. Paper trade (fake money)

```bash
tradebot status
tradebot paper AAPL --qty 2
tradebot status
```

Note cash down, position open, small fee drag on equity.

Optional:

```bash
tradebot paper AAPL --qty 1 --side sell
tradebot status
```

## 5. Experiment (the real learning)

Edit `config.yaml`:

```yaml
signals:
  sma_fast: 10
  sma_slow: 30
```

Save, then:

```bash
tradebot backtest AAPL --period 5y
```

Compare metrics to step 3.  
**Lesson:** fitting parameters to the past is easy; **future** is the hard part.

Restore defaults (`20` / `50`) when done, or keep notes of what you changed.

## 6. Optional — a European ticker

```bash
tradebot analyze SAP.DE
tradebot backtest SAP.DE --period 5y
```

EDGAR sections may be empty for pure EU names; prices still work.

## End-of-session checklist

- [ ] I can activate the venv without help  
- [ ] I know where reports go  
- [ ] I know paper money is fake and local  
- [ ] I wrote at least one “what surprised me” sentence  

Next: [math-concepts.md](math-concepts.md) and [cli-reference.md](cli-reference.md).
