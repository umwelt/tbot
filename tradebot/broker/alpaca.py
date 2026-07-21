"""Alpaca adapter. Paper by default; live only if risk.limits.live_trading_allowed().

Setup:
  1. Free account at https://alpaca.markets → generate PAPER API keys
  2. export ALPACA_API_KEY=...  ALPACA_SECRET_KEY=...
  3. pip install alpaca-py   (or: pip install -e ".[broker]")
"""

from __future__ import annotations

import os

from tradebot.broker.base import Broker, Order
from tradebot.risk import limits


class AlpacaBroker(Broker):
    def __init__(self) -> None:
        try:
            from alpaca.trading.client import TradingClient
        except ImportError as e:
            raise RuntimeError("alpaca-py not installed — run: pip install alpaca-py") from e

        key = os.environ.get("ALPACA_API_KEY")
        secret = os.environ.get("ALPACA_SECRET_KEY")
        if not key or not secret:
            raise RuntimeError("Set ALPACA_API_KEY and ALPACA_SECRET_KEY env vars (paper keys from alpaca.markets)")

        live_ok, reason = limits.live_trading_allowed()
        self.paper = not live_ok
        self.mode_reason = reason
        self.client = TradingClient(key, secret, paper=self.paper)

    def account(self) -> dict:
        a = self.client.get_account()
        return {
            "mode": "PAPER" if self.paper else "LIVE",
            "equity": float(a.equity),
            "cash": float(a.cash),
            "buying_power": float(a.buying_power),
            "status": str(a.status),
        }

    def positions(self) -> list[dict]:
        return [
            {
                "symbol": p.symbol,
                "qty": float(p.qty),
                "avg_entry": float(p.avg_entry_price),
                "current": float(p.current_price),
                "unrealized_pl_pct": round(float(p.unrealized_plpc) * 100, 2),
            }
            for p in self.client.get_all_positions()
        ]

    def submit(self, order: Order) -> dict:
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import LimitOrderRequest, MarketOrderRequest

        side = OrderSide.BUY if order.side == "buy" else OrderSide.SELL
        if order.type == "limit" and order.limit_price:
            req = LimitOrderRequest(symbol=order.symbol, qty=order.qty, side=side,
                                    time_in_force=TimeInForce.DAY, limit_price=order.limit_price)
        else:
            req = MarketOrderRequest(symbol=order.symbol, qty=order.qty, side=side,
                                     time_in_force=TimeInForce.DAY)
        o = self.client.submit_order(req)
        return {"id": str(o.id), "status": str(o.status), "mode": "PAPER" if self.paper else "LIVE"}


def get_broker() -> Broker:
    """Backward-compatible alias — prefer tradebot.broker.get_broker()."""
    return AlpacaBroker()
