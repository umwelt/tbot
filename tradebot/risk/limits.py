"""Position sizing and safety limits. Every order must pass through here."""

from __future__ import annotations

from tradebot import config


def position_size(equity: float, entry: float, stop: float) -> int:
    """Fixed-fractional sizing: risk `risk_per_trade_pct` of equity between entry and stop,
    capped at `max_position_pct` of equity."""
    risk_pct = config.get("risk", "risk_per_trade_pct", default=0.01)
    max_pos_pct = config.get("risk", "max_position_pct", default=0.10)

    per_share_risk = abs(entry - stop)
    if per_share_risk <= 0:
        return 0
    qty_by_risk = (equity * risk_pct) / per_share_risk
    qty_by_cap = (equity * max_pos_pct) / entry
    return max(int(min(qty_by_risk, qty_by_cap)), 0)


def live_trading_allowed() -> tuple[bool, str]:
    """The gate. Live trading requires BOTH config flags flipped deliberately."""
    paper = config.get("broker", "paper", default=True)
    ack = config.get("broker", "i_understand_live_trading_risks", default=False)
    if paper:
        return False, "broker.paper is true — paper mode"
    if not ack:
        return False, "broker.i_understand_live_trading_risks is false — refusing live mode"
    return True, "live trading enabled by config"
