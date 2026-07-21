"""Ratio summary and simple DCF."""

from tradebot.valuation import ratios


def test_ratio_summary_keys(sample_profile):
    rs = ratios.ratio_summary(sample_profile)
    assert rs["P/E (trailing)"] == 30.0
    assert rs["FCF yield"] is not None
    assert abs(rs["FCF yield"] - (100e9 / 3e12)) < 1e-9
    assert rs["P/S"] is not None


def test_simple_dcf_returns_fair_value(sample_profile):
    dcf = ratios.simple_dcf(sample_profile, growth_rate=0.08)
    assert dcf is not None
    assert dcf["fair_value_per_share"] > 0
    assert dcf["assumed_growth"] == 0.08
    assert "upside_pct" in dcf


def test_simple_dcf_none_without_fcf(sample_profile):
    sample_profile["freeCashflow"] = None
    assert ratios.simple_dcf(sample_profile) is None


def test_simple_dcf_none_negative_fcf(sample_profile):
    sample_profile["freeCashflow"] = -1
    assert ratios.simple_dcf(sample_profile) is None
