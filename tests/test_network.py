"""Optional live-data smokes. Skip when offline or providers fail.

  pytest -m network -q
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.network


def test_yahoo_prices_aapl():
    from tradebot.data import yahoo

    df = yahoo.get_prices("AAPL", period="1mo")
    assert not df.empty
    assert "Close" in df.columns


def test_yahoo_profile_aapl():
    from tradebot.data import yahoo

    p = yahoo.get_profile("AAPL")
    assert p.get("longName") or p.get("symbol")


def test_analyze_pipeline_aapl():
    from tradebot.data import yahoo
    from tradebot.signals import technicals

    df = technicals.enrich(yahoo.get_prices("AAPL", period="6mo"))
    read = technicals.current_read(df)
    assert "stance" in read
    assert read["suggested_entry"] > 0


def test_edgar_cik_aapl():
    from tradebot.data import edgar

    cik = edgar.cik_for_symbol("AAPL")
    assert cik is not None
    assert int(cik) > 0
