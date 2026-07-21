"""Local SQLite paper broker — fully offline."""

from __future__ import annotations

import pytest

from tradebot.broker.base import Order
from tradebot.broker.local import LocalPaperBroker


@pytest.fixture
def broker(tmp_path):
    prices = {"AAPL": 100.0, "MSFT": 200.0}

    def price_fn(symbol: str) -> float:
        return prices[symbol.upper()]

    b = LocalPaperBroker(db_path=tmp_path / "paper.db", price_fn=price_fn)
    b.reset(cash=100_000)
    return b


def test_initial_account(broker):
    acct = broker.account()
    assert acct["mode"] == "PAPER"
    assert acct["provider"] == "local"
    assert acct["cash"] == 100_000
    assert acct["equity"] == 100_000
    assert broker.positions() == []


def test_buy_and_mark_to_market(broker):
    result = broker.submit(Order(symbol="AAPL", qty=10, side="buy"))
    assert result["status"] == "filled"
    assert result["fill_price"] > 100  # slippage on buy

    acct = broker.account()
    assert acct["cash"] < 100_000
    pos = broker.positions()
    assert len(pos) == 1
    assert pos[0]["symbol"] == "AAPL"
    assert pos[0]["qty"] == 10
    # equity ≈ initial (fees reduce it slightly)
    assert acct["equity"] < 100_000
    assert acct["equity"] > 99_000


def test_sell_reduces_position(broker):
    broker.submit(Order(symbol="AAPL", qty=10, side="buy"))
    broker.submit(Order(symbol="AAPL", qty=4, side="sell"))
    pos = broker.positions()
    assert pos[0]["qty"] == 6


def test_sell_all_closes_position(broker):
    broker.submit(Order(symbol="AAPL", qty=5, side="buy"))
    broker.submit(Order(symbol="AAPL", qty=5, side="sell"))
    assert broker.positions() == []


def test_insufficient_cash(broker):
    with pytest.raises(RuntimeError, match="Insufficient cash"):
        broker.submit(Order(symbol="AAPL", qty=10_000, side="buy"))


def test_insufficient_shares(broker):
    with pytest.raises(RuntimeError, match="Insufficient shares"):
        broker.submit(Order(symbol="AAPL", qty=1, side="sell"))


def test_add_to_position_avg_entry(broker):
    broker.submit(Order(symbol="AAPL", qty=10, side="buy"))  # ~100.05
    # bump price for second buy via closure
    prices = {"AAPL": 110.0}
    broker.price_fn = lambda s: prices[s.upper()]
    broker.submit(Order(symbol="AAPL", qty=10, side="buy"))
    pos = broker.positions()[0]
    assert pos["qty"] == 20
    assert 100 < pos["avg_entry"] < 110.5


def test_get_broker_local(tmp_path, monkeypatch):
    from tradebot import config
    from tradebot.broker import get_broker

    config.load.cache_clear()
    # Force local provider + temp DB via env-less monkeypatch of get
    orig = config.get

    def fake_get(*keys, default=None):
        if keys == ("broker", "provider"):
            return "local"
        if keys == ("broker", "local", "db_path"):
            return str(tmp_path / "factory.db")
        if keys == ("broker", "local", "initial_cash"):
            return 50_000
        return orig(*keys, default=default)

    monkeypatch.setattr(config, "get", fake_get)
    b = get_broker()
    assert b.account()["provider"] == "local"
    assert b.account()["cash"] == 50_000
