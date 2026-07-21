"""Local SQLite paper broker — no API keys, no signup.

Fills market orders at the latest Yahoo daily close ± config slippage/fees.
State lives in a local DB (default: data/paper.db). Always PAPER mode.
"""

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from tradebot import config
from tradebot.broker.base import Broker, Order


def resolve_db_path(path: str | Path | None = None) -> Path:
    if path is not None:
        p = Path(path)
        return p if p.is_absolute() else Path.cwd() / p
    raw = config.get("broker", "local", "db_path", default="data/paper.db")
    p = Path(raw)
    if p.is_absolute():
        return p
    # Project root next to config.yaml / package parent
    project = Path(__file__).resolve().parent.parent.parent
    return project / p


class LocalPaperBroker(Broker):
    """Simulated brokerage with persistent cash + positions."""

    def __init__(
        self,
        db_path: str | Path | None = None,
        price_fn: Callable[[str], float] | None = None,
    ) -> None:
        self.db_path = resolve_db_path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.price_fn = price_fn or self._yahoo_last
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        initial = float(
            config.get("broker", "local", "initial_cash",
                       default=config.get("backtest", "initial_cash", default=100_000))
        )
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS account (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    cash REAL NOT NULL,
                    initial_cash REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS positions (
                    symbol TEXT PRIMARY KEY,
                    qty REAL NOT NULL,
                    avg_entry REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS orders (
                    id TEXT PRIMARY KEY,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    qty REAL NOT NULL,
                    fill_price REAL NOT NULL,
                    fees REAL NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            row = conn.execute("SELECT cash FROM account WHERE id = 1").fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO account (id, cash, initial_cash) VALUES (1, ?, ?)",
                    (initial, initial),
                )

    @staticmethod
    def _yahoo_last(symbol: str) -> float:
        from tradebot.data import yahoo

        df = yahoo.get_prices(symbol, period="5d")
        if df.empty:
            raise ValueError(f"No price data for {symbol}")
        return float(df["Close"].iloc[-1])

    def account(self) -> dict:
        cash = self._cash()
        mtm = 0.0
        for p in self._raw_positions():
            try:
                px = self.price_fn(p["symbol"])
            except Exception:
                px = p["avg_entry"]
            mtm += p["qty"] * px
        equity = cash + mtm
        return {
            "mode": "PAPER",
            "provider": "local",
            "equity": round(equity, 2),
            "cash": round(cash, 2),
            "buying_power": round(cash, 2),
            "status": "ACTIVE",
            "db_path": str(self.db_path),
        }

    def positions(self) -> list[dict]:
        out = []
        for p in self._raw_positions():
            try:
                current = self.price_fn(p["symbol"])
            except Exception:
                current = p["avg_entry"]
            pl_pct = ((current / p["avg_entry"]) - 1) * 100 if p["avg_entry"] else 0.0
            out.append({
                "symbol": p["symbol"],
                "qty": p["qty"],
                "avg_entry": round(p["avg_entry"], 4),
                "current": round(current, 4),
                "unrealized_pl_pct": round(pl_pct, 2),
            })
        return out

    def submit(self, order: Order) -> dict:
        side = order.side.lower()
        if side not in ("buy", "sell"):
            raise ValueError("side must be buy or sell")
        if order.qty <= 0:
            raise ValueError("qty must be positive")

        symbol = order.symbol.upper()
        fees_pct = float(config.get("backtest", "fees_pct", default=0.001))
        slip = float(config.get("backtest", "slippage_pct", default=0.0005))

        raw_px = float(order.limit_price) if (order.type == "limit" and order.limit_price) else self.price_fn(symbol)
        if side == "buy":
            fill = raw_px * (1 + slip)
        else:
            fill = raw_px * (1 - slip)

        notional = fill * order.qty
        fees = notional * fees_pct
        order_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        with self._connect() as conn:
            cash = float(conn.execute("SELECT cash FROM account WHERE id = 1").fetchone()["cash"])
            pos = conn.execute(
                "SELECT qty, avg_entry FROM positions WHERE symbol = ?", (symbol,)
            ).fetchone()
            held = float(pos["qty"]) if pos else 0.0
            avg = float(pos["avg_entry"]) if pos else 0.0

            if side == "buy":
                cost = notional + fees
                if cost > cash + 1e-9:
                    raise RuntimeError(
                        f"Insufficient cash: need {cost:,.2f}, have {cash:,.2f}"
                    )
                new_cash = cash - cost
                new_qty = held + order.qty
                new_avg = ((held * avg) + (order.qty * fill)) / new_qty if new_qty else 0.0
                conn.execute("UPDATE account SET cash = ? WHERE id = 1", (new_cash,))
                conn.execute(
                    """
                    INSERT INTO positions (symbol, qty, avg_entry) VALUES (?, ?, ?)
                    ON CONFLICT(symbol) DO UPDATE SET qty = excluded.qty, avg_entry = excluded.avg_entry
                    """,
                    (symbol, new_qty, new_avg),
                )
            else:
                if order.qty > held + 1e-9:
                    raise RuntimeError(
                        f"Insufficient shares of {symbol}: need {order.qty}, have {held}"
                    )
                proceeds = notional - fees
                new_cash = cash + proceeds
                new_qty = held - order.qty
                conn.execute("UPDATE account SET cash = ? WHERE id = 1", (new_cash,))
                if new_qty <= 1e-9:
                    conn.execute("DELETE FROM positions WHERE symbol = ?", (symbol,))
                else:
                    conn.execute(
                        "UPDATE positions SET qty = ? WHERE symbol = ?",
                        (new_qty, symbol),
                    )

            conn.execute(
                """
                INSERT INTO orders (id, symbol, side, qty, fill_price, fees, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (order_id, symbol, side, float(order.qty), fill, fees, "filled", now),
            )

        return {
            "id": order_id,
            "status": "filled",
            "mode": "PAPER",
            "provider": "local",
            "fill_price": round(fill, 4),
            "fees": round(fees, 4),
        }

    def reset(self, cash: float | None = None) -> None:
        """Wipe positions/orders and restore cash (for tests / fresh start)."""
        initial = float(
            cash
            if cash is not None
            else config.get("broker", "local", "initial_cash",
                            default=config.get("backtest", "initial_cash", default=100_000))
        )
        with self._connect() as conn:
            conn.execute("DELETE FROM positions")
            conn.execute("DELETE FROM orders")
            conn.execute(
                "UPDATE account SET cash = ?, initial_cash = ? WHERE id = 1",
                (initial, initial),
            )

    def _cash(self) -> float:
        with self._connect() as conn:
            return float(conn.execute("SELECT cash FROM account WHERE id = 1").fetchone()["cash"])

    def _raw_positions(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT symbol, qty, avg_entry FROM positions ORDER BY symbol").fetchall()
        return [{"symbol": r["symbol"], "qty": float(r["qty"]), "avg_entry": float(r["avg_entry"])} for r in rows]
