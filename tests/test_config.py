"""Config loading smoke tests."""

from pathlib import Path

from tradebot import config


def test_load_finds_project_config():
    cfg = config.load()
    assert isinstance(cfg, dict)
    assert "signals" in cfg or "broker" in cfg or "data" in cfg


def test_get_nested_defaults():
    # Known keys from config.yaml when present; defaults when not
    fast = config.get("signals", "sma_fast", default=20)
    assert fast == 20 or isinstance(fast, int)


def test_get_missing_returns_default():
    assert config.get("nope", "missing", default=42) == 42


def test_load_explicit_path(tmp_path: Path):
    p = tmp_path / "cfg.yaml"
    p.write_text("risk:\n  max_position_pct: 0.05\n")
    config.load.cache_clear()
    cfg = config.load(str(p))
    assert cfg["risk"]["max_position_pct"] == 0.05
