"""Simple long-only backtester: SMA crossover with RSI filter, fees and slippage.

Good enough to compare strategy variants honestly on daily bars. For large
parameter sweeps install vectorbt (`pip install tradebot[backtest]`) — this
module keeps zero heavy dependencies on purpose.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from tradebot import config
from tradebot.signals import technicals


@dataclass
class BacktestResult:
    symbol: str
    start: str
    end: str
    n_trades: int
    win_rate: float
    total_return_pct: float
    buy_hold_return_pct: float
    cagr_pct: float
    max_drawdown_pct: float
    sharpe: float
    trades: list[dict] = field(default_factory=list)

    def summary(self) -> dict:
        d = self.__dict__.copy()
        d.pop("trades")
        return d


def sma_cross_strategy(df: pd.DataFrame) -> pd.Series:
    """1 = long, 0 = flat. Long when fast SMA > slow SMA and RSI not overbought."""
    overbought = config.get("signals", "rsi_overbought", default=70)
    pos = ((df["sma_fast"] > df["sma_slow"]) & (df["rsi"] < overbought)).astype(int)
    return pos.shift(1).fillna(0)  # act on next bar — no lookahead


def run(symbol: str, prices: pd.DataFrame) -> BacktestResult:
    fees = config.get("backtest", "fees_pct", default=0.001)
    slip = config.get("backtest", "slippage_pct", default=0.0005)
    cash0 = config.get("backtest", "initial_cash", default=100_000)

    df = technicals.enrich(prices).dropna(subset=["sma_slow", "rsi"])
    pos = sma_cross_strategy(df)
    ret = df["Close"].pct_change().fillna(0)

    cost = (fees + slip) * pos.diff().abs().fillna(0)   # pay on each position change
    strat_ret = pos * ret - cost
    equity = cash0 * (1 + strat_ret).cumprod()

    # trades log
    trades = []
    entry_px = None
    entry_dt = None
    for dt, (p_prev, p_now, px) in zip(df.index[1:], zip(pos.iloc[:-1], pos.iloc[1:], df["Close"].iloc[1:])):
        if p_prev == 0 and p_now == 1:
            entry_px, entry_dt = px, dt
        elif p_prev == 1 and p_now == 0 and entry_px:
            trades.append({
                "entry_date": str(entry_dt.date()), "entry": round(float(entry_px), 2),
                "exit_date": str(dt.date()), "exit": round(float(px), 2),
                "return_pct": round((px / entry_px - 1) * 100, 2),
            })
            entry_px = None

    wins = [t for t in trades if t["return_pct"] > 0]
    total_ret = equity.iloc[-1] / cash0 - 1
    bh_ret = df["Close"].iloc[-1] / df["Close"].iloc[0] - 1
    years = max((df.index[-1] - df.index[0]).days / 365.25, 1e-9)
    cagr = (1 + total_ret) ** (1 / years) - 1
    dd = (equity / equity.cummax() - 1).min()
    vol = strat_ret.std() * math.sqrt(252)
    sharpe = (strat_ret.mean() * 252) / vol if vol > 0 else 0.0

    return BacktestResult(
        symbol=symbol,
        start=str(df.index[0].date()),
        end=str(df.index[-1].date()),
        n_trades=len(trades),
        win_rate=round(len(wins) / len(trades) * 100, 1) if trades else float("nan"),
        total_return_pct=round(total_ret * 100, 2),
        buy_hold_return_pct=round(bh_ret * 100, 2),
        cagr_pct=round(cagr * 100, 2),
        max_drawdown_pct=round(float(dd) * 100, 2),
        sharpe=round(float(sharpe), 2),
        trades=trades,
    )
