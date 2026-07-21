"""Valuation: ratio summary + simple FCF-based DCF.

The DCF is deliberately simple and assumption-driven — it gives a sanity-check
intrinsic value range, not truth. All assumptions live in config.yaml.
"""

from __future__ import annotations

from typing import Any

from tradebot import config


def ratio_summary(profile: dict[str, Any]) -> dict[str, Any]:
    mc = profile.get("marketCap")
    fcf = profile.get("freeCashflow")
    rev = profile.get("totalRevenue")
    return {
        "P/E (trailing)": profile.get("trailingPE"),
        "P/E (forward)": profile.get("forwardPE"),
        "P/B": profile.get("priceToBook"),
        "EV/EBITDA": profile.get("enterpriseToEbitda"),
        "FCF yield": (fcf / mc) if (fcf and mc) else None,
        "P/S": (mc / rev) if (mc and rev) else None,
        "ROE": profile.get("returnOnEquity"),
        "Net margin": profile.get("profitMargins"),
        "Revenue growth (yoy)": profile.get("revenueGrowth"),
        "Dividend yield": profile.get("dividendYield"),
        "Beta": profile.get("beta"),
    }


def simple_dcf(profile: dict[str, Any], growth_rate: float | None = None) -> dict[str, Any] | None:
    """Per-share intrinsic value from free cash flow.

    FCF grows at `growth_rate` for N years, then terminal growth. Discount at WACC.
    Returns None when FCF or share count is unavailable (e.g. banks, many EU tickers).
    """
    fcf = profile.get("freeCashflow")
    shares = profile.get("sharesOutstanding")
    cash = profile.get("totalCash") or 0
    debt = profile.get("totalDebt") or 0
    if not fcf or not shares or fcf <= 0:
        return None

    r = config.get("valuation", "dcf", "discount_rate", default=0.09)
    g_term = config.get("valuation", "dcf", "terminal_growth", default=0.025)
    years = config.get("valuation", "dcf", "growth_years", default=5)
    g = growth_rate if growth_rate is not None else min(max(profile.get("revenueGrowth") or 0.05, 0.0), 0.20)

    pv = 0.0
    f = fcf
    for t in range(1, years + 1):
        f *= (1 + g)
        pv += f / (1 + r) ** t
    terminal = f * (1 + g_term) / (r - g_term)
    pv += terminal / (1 + r) ** years

    equity_value = pv + cash - debt
    fair = equity_value / shares
    price = profile.get("currentPrice")
    return {
        "assumed_growth": g,
        "discount_rate": r,
        "terminal_growth": g_term,
        "fair_value_per_share": fair,
        "current_price": price,
        "upside_pct": ((fair / price) - 1) if price else None,
    }
