"""Technical indicators and current_read on synthetic prices."""

from tradebot.signals import technicals


def test_enrich_adds_columns(sample_prices):
    df = technicals.enrich(sample_prices)
    for col in ("sma_fast", "sma_slow", "rsi", "macd", "signal", "hist", "atr"):
        assert col in df.columns
    # after warmup, last row should be finite
    last = df.iloc[-1]
    assert last["rsi"] == last["rsi"]  # not NaN
    assert last["atr"] > 0


def test_current_read_shape(sample_prices):
    df = technicals.enrich(sample_prices)
    read = technicals.current_read(df)
    assert "stance" in read
    assert "suggested_entry" in read
    assert "suggested_stop" in read
    assert "suggested_target" in read
    assert read["suggested_stop"] < read["suggested_entry"] < read["suggested_target"]
    assert read["rsi_state"] in ("oversold", "overbought", "neutral")
    assert read["trend"] in ("uptrend", "downtrend")


def test_sma_and_rsi_basic():
    import pandas as pd

    close = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0] * 10)
    s = technicals.sma(close, 5)
    assert s.iloc[-1] == close.iloc[-5:].mean()
    r = technicals.rsi(close, 14)
    assert 0 <= r.iloc[-1] <= 100
