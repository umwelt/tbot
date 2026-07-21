"""Backtest engine on synthetic prices."""

from tradebot.backtest import engine


def test_run_returns_summary_fields(sample_prices):
    res = engine.run("TEST", sample_prices)
    s = res.summary()
    assert s["symbol"] == "TEST"
    assert "total_return_pct" in s
    assert "buy_hold_return_pct" in s
    assert "max_drawdown_pct" in s
    assert "sharpe" in s
    assert s["n_trades"] >= 0
    assert res.start <= res.end


def test_sma_cross_no_lookahead(sample_prices):
    from tradebot.signals import technicals

    df = technicals.enrich(sample_prices).dropna(subset=["sma_slow", "rsi"])
    pos = engine.sma_cross_strategy(df)
    # first bar after shift should be flat (0)
    assert pos.iloc[0] == 0
    assert set(pos.unique()).issubset({0, 1})


def test_trades_have_expected_keys(sample_prices):
    res = engine.run("TEST", sample_prices)
    if res.trades:
        t = res.trades[0]
        assert {"entry_date", "entry", "exit_date", "exit", "return_pct"} <= set(t)
