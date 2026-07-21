"""Yahoo Finance provider (via yfinance). Free, unofficial — good for daily bars,
profiles, holders and news. Works for US and most European tickers (e.g. ASML.AS, SAP.DE).
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import yfinance as yf

from tradebot import config


def ticker(symbol: str) -> yf.Ticker:
    return yf.Ticker(symbol)


def get_prices(symbol: str, period: str | None = None, interval: str | None = None) -> pd.DataFrame:
    period = period or config.get("data", "price_period", default="2y")
    interval = interval or config.get("data", "price_interval", default="1d")
    df = ticker(symbol).history(period=period, interval=interval, auto_adjust=True)
    if df.empty:
        raise ValueError(f"No price data for '{symbol}' — check the symbol (EU tickers need a suffix, e.g. SAP.DE)")
    return df


def get_profile(symbol: str) -> dict[str, Any]:
    info = ticker(symbol).info or {}
    keys = [
        "longName", "symbol", "exchange", "currency", "country", "sector", "industry",
        "longBusinessSummary", "website", "fullTimeEmployees", "marketCap",
        "trailingPE", "forwardPE", "priceToBook", "enterpriseToEbitda", "dividendYield",
        "beta", "fiftyTwoWeekHigh", "fiftyTwoWeekLow", "currentPrice",
        "totalRevenue", "ebitda", "freeCashflow", "totalCash", "totalDebt",
        "returnOnEquity", "profitMargins", "revenueGrowth", "sharesOutstanding",
        "heldPercentInsiders", "heldPercentInstitutions", "shortPercentOfFloat",
        "recommendationKey", "targetMeanPrice", "numberOfAnalystOpinions",
    ]
    return {k: info.get(k) for k in keys}


def get_officers(symbol: str) -> list[dict[str, Any]]:
    info = ticker(symbol).info or {}
    out = []
    for o in info.get("companyOfficers", []) or []:
        out.append({
            "name": o.get("name"),
            "title": o.get("title"),
            "age": o.get("age"),
            "totalPay": o.get("totalPay"),
        })
    return out


def get_holders(symbol: str) -> dict[str, pd.DataFrame]:
    t = ticker(symbol)
    out: dict[str, pd.DataFrame] = {}
    for name, attr in [
        ("major", "major_holders"),
        ("institutional", "institutional_holders"),
        ("mutualfund", "mutualfund_holders"),
        ("insider_transactions", "insider_transactions"),
    ]:
        try:
            df = getattr(t, attr)
            if isinstance(df, pd.DataFrame) and not df.empty:
                out[name] = df
        except Exception:
            pass
    return out


def get_news(symbol: str, limit: int = 10) -> list[dict[str, Any]]:
    items = []
    try:
        raw = ticker(symbol).news or []
    except Exception:
        raw = []
    for n in raw[:limit]:
        content = n.get("content", n)  # yfinance >=0.2.50 nests under 'content'
        items.append({
            "title": content.get("title"),
            "publisher": (content.get("provider") or {}).get("displayName") if isinstance(content.get("provider"), dict) else content.get("publisher"),
            "published": content.get("pubDate") or content.get("providerPublishTime"),
            "url": (content.get("canonicalUrl") or {}).get("url") if isinstance(content.get("canonicalUrl"), dict) else content.get("link"),
        })
    return items


def get_financials(symbol: str) -> dict[str, pd.DataFrame]:
    t = ticker(symbol)
    out: dict[str, pd.DataFrame] = {}
    for name, attr in [
        ("income", "income_stmt"),
        ("balance", "balance_sheet"),
        ("cashflow", "cashflow"),
    ]:
        try:
            df = getattr(t, attr)
            if isinstance(df, pd.DataFrame) and not df.empty:
                out[name] = df
        except Exception:
            pass
    return out
