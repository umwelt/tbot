"""Technical indicators and a current entry/exit read. Pure pandas — no TA-Lib needed."""

from __future__ import annotations

import pandas as pd

from tradebot import config


def sma(close: pd.Series, window: int) -> pd.Series:
    return close.rolling(window).mean()


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, adjust=False).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    line = ema_fast - ema_slow
    sig = line.ewm(span=signal, adjust=False).mean()
    return pd.DataFrame({"macd": line, "signal": sig, "hist": line - sig})


def enrich(prices: pd.DataFrame) -> pd.DataFrame:
    """Add indicator columns to a yfinance OHLCV frame."""
    cfg_fast = config.get("signals", "sma_fast", default=20)
    cfg_slow = config.get("signals", "sma_slow", default=50)
    rsi_p = config.get("signals", "rsi_period", default=14)

    df = prices.copy()
    df["sma_fast"] = sma(df["Close"], cfg_fast)
    df["sma_slow"] = sma(df["Close"], cfg_slow)
    df["rsi"] = rsi(df["Close"], rsi_p)
    df = df.join(macd(df["Close"]))
    df["atr"] = (df["High"] - df["Low"]).rolling(14).mean()
    return df


def current_read(df: pd.DataFrame) -> dict:
    """Summarize the latest bar into a trade idea: stance, entry, stop, target."""
    last = df.iloc[-1]
    oversold = config.get("signals", "rsi_oversold", default=30)
    overbought = config.get("signals", "rsi_overbought", default=70)

    trend = "uptrend" if last["sma_fast"] > last["sma_slow"] else "downtrend"
    momentum = "bullish" if last["macd"] > last["signal"] else "bearish"
    rsi_state = ("oversold" if last["rsi"] < oversold
                 else "overbought" if last["rsi"] > overbought
                 else "neutral")

    score = sum([
        1 if trend == "uptrend" else -1,
        1 if momentum == "bullish" else -1,
        1 if rsi_state == "oversold" else -1 if rsi_state == "overbought" else 0,
    ])
    stance = "LONG bias" if score >= 2 else "SHORT/avoid bias" if score <= -2 else "NEUTRAL / wait"

    atr = last["atr"]
    close = last["Close"]
    return {
        "close": round(float(close), 2),
        "trend": trend,
        "momentum": momentum,
        "rsi": round(float(last["rsi"]), 1),
        "rsi_state": rsi_state,
        "stance": stance,
        "suggested_entry": round(float(close), 2),
        "suggested_stop": round(float(close - 2 * atr), 2),
        "suggested_target": round(float(close + 3 * atr), 2),
        "note": "Entry/stop/target are ATR-based mechanical levels, not advice.",
    }
