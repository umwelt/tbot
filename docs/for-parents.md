# For parents / mentors

You help with **setup and safety**. Your kid does the **thinking, experiments, and notes**.

## Your job (≈ 30–60 min once)

1. Install Python 3.10+ and git if missing.  
2. Clone the repo (or accept a zip once, then prefer git).  
3. Run `./scripts/bootstrap.sh` (or walk through [setup.md](setup.md)).  
4. Confirm: `tradebot analyze AAPL` prints a table.  
5. Point them to [first-session.md](first-session.md).  

## Not your job

- Picking stocks for them  
- Interpreting “LONG bias” as a buy order  
- Connecting real brokerage money  
- Debugging every indicator formula (point them to [math-concepts.md](math-concepts.md))  

## Safety boundaries (agree out loud)

| Boundary | Default in this project |
|---|---|
| Real money | **Off.** Local paper only. |
| Live API brokers | Optional, not needed for the course of study |
| Sharing keys | Never put keys in chat, screenshots, or git |
| Time | Research sessions with a notebook beat gambling sessions |

If they ever ask for live trading: require months of paper journal + understanding of max drawdown and fees. The code itself gates live mode behind two config flags.

## Good questions to ask them

- “What does the backtest compare the strategy *against*?” (buy & hold)  
- “If you change SMA windows until the past looks perfect, what did you just do?” (overfit)  
- “What does a 2×ATR stop mean in words?”  
- “Why might a great backtest still fail next year?”  

## When something fails

1. Are they in the venv? (`which python` should show `.venv`)  
2. [troubleshooting.md](troubleshooting.md)  
3. Re-run `./scripts/bootstrap.sh`  
4. Offline tests: `pytest -m "not network" -q`  

Yahoo outages happen. Offline tests should still pass.

## Learning goals (first-year math overlap)

- Discrete averages and rolling windows (SMA)  
- Ratios and relative strength ideas (RSI)  
- Discounting cash flows (DCF)  
- Percent returns, CAGR, max drawdown  
- Risk as “how much can I lose if the stop hits?”  

The bot is a **lab**, not a career path or a guarantee of profit.
