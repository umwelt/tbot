"""Load and access config.yaml."""

from __future__ import annotations

import functools
from pathlib import Path
from typing import Any

import yaml

DEFAULT_PATHS = [
    Path.cwd() / "config.yaml",
    Path(__file__).resolve().parent.parent / "config.yaml",
]


@functools.lru_cache(maxsize=1)
def load(path: str | None = None) -> dict[str, Any]:
    candidates = [Path(path)] if path else DEFAULT_PATHS
    for p in candidates:
        if p.is_file():
            with open(p) as f:
                return yaml.safe_load(f) or {}
    return {}


def get(*keys: str, default: Any = None) -> Any:
    node: Any = load()
    for k in keys:
        if not isinstance(node, dict) or k not in node:
            return default
        node = node[k]
    return node
