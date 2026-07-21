"""CLI smoke tests with mocked market data (no network)."""

from __future__ import annotations

from unittest.mock import patch

from typer.testing import CliRunner

from tradebot.cli import app

runner = CliRunner()


def test_analyze_cli(sample_prices):
    with patch("tradebot.data.yahoo.get_prices", return_value=sample_prices):
        result = runner.invoke(app, ["analyze", "TEST"])
    assert result.exit_code == 0, result.output
    out = result.output.lower()
    assert "test" in out or "stance" in out or "rsi" in out


def test_backtest_cli(sample_prices):
    with patch("tradebot.data.yahoo.get_prices", return_value=sample_prices):
        result = runner.invoke(app, ["backtest", "TEST", "--period", "1y"])
    assert result.exit_code == 0, result.output
    out = result.output.lower()
    assert "return" in out or "sharpe" in out or "buy" in out


def test_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for cmd in ("research", "analyze", "backtest", "paper", "status"):
        assert cmd in result.output
