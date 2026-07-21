"""Shared fixtures: synthetic OHLCV + sample profile (no network)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from tradebot import config


@pytest.fixture(autouse=True)
def _clear_config_cache():
    """config.load is lru_cached; clear between tests so path/monkeypatch stays honest."""
    config.load.cache_clear()
    yield
    config.load.cache_clear()


@pytest.fixture
def sample_prices() -> pd.DataFrame:
    """~2 years of synthetic daily OHLCV with a mild uptrend + noise."""
    n = 400
    rng = np.random.default_rng(42)
    idx = pd.bdate_range("2023-01-03", periods=n, freq="B")
    close = 100 * np.cumprod(1 + rng.normal(0.0004, 0.012, size=n))
    high = close * (1 + rng.uniform(0.001, 0.015, size=n))
    low = close * (1 - rng.uniform(0.001, 0.015, size=n))
    open_ = close * (1 + rng.normal(0, 0.003, size=n))
    volume = rng.integers(1_000_000, 5_000_000, size=n)
    return pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=idx,
    )


@pytest.fixture
def sample_profile() -> dict:
    return {
        "longName": "Test Corp",
        "symbol": "TEST",
        "sector": "Technology",
        "industry": "Software",
        "country": "United States",
        "currency": "USD",
        "fullTimeEmployees": 1000,
        "longBusinessSummary": "A test company for unit tests.",
        "marketCap": 3_000_000_000_000,
        "currentPrice": 200.0,
        "fiftyTwoWeekLow": 150.0,
        "fiftyTwoWeekHigh": 250.0,
        "trailingPE": 30.0,
        "forwardPE": 27.0,
        "priceToBook": 45.0,
        "enterpriseToEbitda": 22.0,
        "freeCashflow": 100_000_000_000,
        "totalRevenue": 400_000_000_000,
        "totalCash": 50_000_000_000,
        "totalDebt": 20_000_000_000,
        "sharesOutstanding": 15_000_000_000,
        "returnOnEquity": 1.5,
        "profitMargins": 0.25,
        "revenueGrowth": 0.08,
        "dividendYield": 0.005,
        "beta": 1.2,
        "heldPercentInsiders": 0.02,
        "heldPercentInstitutions": 0.60,
        "shortPercentOfFloat": 0.01,
        "recommendationKey": "buy",
        "targetMeanPrice": 220.0,
        "numberOfAnalystOpinions": 30,
    }
