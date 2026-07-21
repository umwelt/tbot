"""Broker adapters. Select provider via config.yaml → broker.provider."""

from __future__ import annotations

from tradebot.broker.base import Broker, Order


def get_broker() -> Broker:
    """Return the configured broker (local by default — no API keys)."""
    from tradebot import config

    provider = (config.get("broker", "provider", default="local") or "local").lower()
    if provider in ("local", "none", "sim", "paper"):
        from tradebot.broker.local import LocalPaperBroker

        return LocalPaperBroker()
    if provider == "alpaca":
        from tradebot.broker.alpaca import AlpacaBroker

        return AlpacaBroker()
    if provider == "ibkr":
        raise RuntimeError("IBKR adapter not implemented yet — use broker.provider: local")
    raise RuntimeError(
        f"Unknown broker.provider={provider!r}. Use: local | alpaca (ibkr todo)"
    )


__all__ = ["Broker", "Order", "get_broker"]
