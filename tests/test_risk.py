"""Position sizing and live-trading gate."""

from tradebot.risk import limits


def test_position_size_caps_by_risk_and_max_pct():
    # equity 100k, 1% risk, entry 100, stop 95 → $1000 risk / $5 = 200 shares
    # max 10% of equity → $10k / $100 = 100 shares → min is 100
    qty = limits.position_size(equity=100_000, entry=100.0, stop=95.0)
    assert qty == 100


def test_position_size_risk_binds_when_stop_wide():
    # wide stop: risk binds below max position
    qty = limits.position_size(equity=100_000, entry=100.0, stop=50.0)
    # risk: 1000 / 50 = 20; cap: 100 → 20
    assert qty == 20


def test_position_size_zero_when_no_stop_distance():
    assert limits.position_size(100_000, 100.0, 100.0) == 0


def test_live_trading_blocked_by_default():
    ok, reason = limits.live_trading_allowed()
    assert ok is False
    assert "paper" in reason.lower() or "risk" in reason.lower()
