"""Research report assembly with mocked data providers."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pandas as pd

from tradebot import config as real_config
from tradebot.research import report


def test_build_report_offline(sample_prices, sample_profile, tmp_path: Path):
    holders = {
        "institutional": pd.DataFrame(
            {
                "Holder": ["Fund A", "Fund B"],
                "pctHeld": [0.05, 0.03],
                "Shares": [1e8, 5e7],
                "Value": [2e10, 1e10],
            }
        )
    }
    officers = [{"name": "Jane Doe", "title": "CEO", "totalPay": 2_000_000}]
    news = [{"title": "Test news", "url": "https://example.com", "publisher": "Wire"}]
    filings = [{"date": "2026-06-01", "form": "4", "url": "https://sec.gov/x"}]
    big = [{"date": "2026-05-01", "form": "10-K", "url": "https://sec.gov/y"}]

    # Capture real get *before* patching — config is a shared module object.
    orig_get = real_config.get

    def config_get(*keys, default=None):
        if keys == ("reports_dir",):
            return str(tmp_path)
        return orig_get(*keys, default=default)

    with (
        patch("tradebot.research.report.yahoo.get_profile", return_value=sample_profile),
        patch("tradebot.research.report.yahoo.get_officers", return_value=officers),
        patch("tradebot.research.report.yahoo.get_holders", return_value=holders),
        patch("tradebot.research.report.yahoo.get_news", return_value=news),
        patch("tradebot.research.report.yahoo.get_prices", return_value=sample_prices),
        patch("tradebot.research.report.edgar.insider_activity", return_value=filings),
        patch("tradebot.research.report.edgar.recent_filings", return_value=big),
        patch("tradebot.research.report.edgar.company_facts", return_value={}),
        patch.object(real_config, "get", side_effect=config_get),
    ):
        md, ctx = report.build("TEST", status=lambda *_: None)
        path = report.save("TEST", md)

    assert "Test Corp" in md
    assert "Jane Doe" in md
    assert "Valuation" in md
    assert "Technical position" in md
    assert "Form 4" in md
    assert ctx["symbol"] == "TEST"
    assert "technical" in ctx
    assert path.exists()
    assert path.parent == tmp_path
    assert path.read_text().startswith("#")
