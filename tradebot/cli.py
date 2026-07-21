"""tradebot CLI.

  tradebot research AAPL          # full research report → reports/AAPL_<date>.md
  tradebot analyze AAPL           # technical read: stance, entry/stop/target
  tradebot backtest AAPL          # SMA-cross backtest with fees vs buy & hold
  tradebot paper AAPL --qty 10    # simulated order (local SQLite paper by default)
  tradebot status                 # paper account equity + open positions
"""

from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


def _status(msg: str) -> None:
    console.print(f"[dim]→ {msg}[/dim]")


@app.command()
def research(symbol: str):
    """Run the full research pipeline and write a markdown report."""
    from tradebot.research import report

    md, ctx = report.build(symbol, status=_status)
    path = report.save(symbol, md)
    read = ctx.get("technical", {})
    console.print(f"\n[bold green]Report written:[/bold green] {path}")
    if read:
        console.print(f"[bold]{symbol.upper()}[/bold] close {read['close']} · {read['stance']} · "
                      f"RSI {read['rsi']} ({read['rsi_state']})")


@app.command()
def analyze(symbol: str):
    """Quick technical read on the latest data."""
    from tradebot.data import yahoo
    from tradebot.signals import technicals

    _status("Fetching prices…")
    df = technicals.enrich(yahoo.get_prices(symbol))
    read = technicals.current_read(df)
    t = Table(title=f"{symbol.upper()} — technical read")
    t.add_column("metric"); t.add_column("value")
    for k, v in read.items():
        if k != "note":
            t.add_row(k, str(v))
    console.print(t)
    console.print(f"[dim]{read['note']}[/dim]")


@app.command()
def backtest(symbol: str, period: str = typer.Option("5y", help="history window, e.g. 2y, 5y, max")):
    """Backtest the SMA-cross strategy with fees/slippage vs buy & hold."""
    from tradebot.backtest import engine
    from tradebot.data import yahoo

    _status(f"Fetching {period} of prices…")
    prices = yahoo.get_prices(symbol, period=period)
    res = engine.run(symbol, prices)
    t = Table(title=f"{symbol.upper()} — SMA-cross backtest ({res.start} → {res.end})")
    t.add_column("metric"); t.add_column("value")
    for k, v in res.summary().items():
        if k not in ("symbol", "start", "end"):
            t.add_row(k, str(v))
    console.print(t)
    if res.trades:
        lt = Table(title=f"last {min(5, len(res.trades))} trades")
        for col in res.trades[0]:
            lt.add_column(col)
        for tr in res.trades[-5:]:
            lt.add_row(*[str(x) for x in tr.values()])
        console.print(lt)
    console.print("[dim]Past performance ≠ future results. Validate out-of-sample before trusting anything.[/dim]")


@app.command()
def paper(
    symbol: str,
    side: str = typer.Option("buy", help="buy | sell"),
    qty: int = typer.Option(0, help="shares; 0 = auto-size from risk config"),
):
    """Submit a simulated paper order (local SQLite by default; Alpaca if configured)."""
    from tradebot.broker import get_broker
    from tradebot.broker.base import Order
    from tradebot.data import yahoo
    from tradebot.risk import limits
    from tradebot.signals import technicals

    broker = get_broker()
    acct = broker.account()
    provider = acct.get("provider") or "broker"
    console.print(
        f"Account mode: [bold]{acct['mode']}[/bold] ({provider}) · equity {acct['equity']:,.0f}"
    )
    if acct["mode"] != "PAPER":
        typer.confirm("⚠ LIVE account — really submit a real order?", abort=True)

    if qty == 0:
        _status("Auto-sizing from risk config…")
        df = technicals.enrich(yahoo.get_prices(symbol))
        read = technicals.current_read(df)
        qty = limits.position_size(acct["equity"], read["suggested_entry"], read["suggested_stop"])
        console.print(f"Sized {qty} shares (entry {read['suggested_entry']}, stop {read['suggested_stop']})")
        if qty == 0:
            console.print("[red]Risk sizing returned 0 shares — aborting.[/red]")
            raise typer.Exit(1)

    result = broker.submit(Order(symbol=symbol.upper(), qty=qty, side=side))
    extra = ""
    if "fill_price" in result:
        extra = f" · fill {result['fill_price']} · fees {result.get('fees', 0)}"
    console.print(
        f"[green]Order {result['status']}[/green] · id {result['id']} · "
        f"mode {result['mode']}{extra}"
    )


@app.command()
def status():
    """Paper account equity and open positions."""
    from tradebot.broker import get_broker

    broker = get_broker()
    acct = broker.account()
    provider = acct.get("provider") or ""
    label = f"{acct['mode']}" + (f"/{provider}" if provider else "")
    console.print(
        f"[bold]{label}[/bold] account · equity {acct['equity']:,.2f} · "
        f"cash {acct['cash']:,.2f} · buying power {acct['buying_power']:,.2f}"
    )
    if acct.get("db_path"):
        console.print(f"[dim]ledger: {acct['db_path']}[/dim]")
    pos = broker.positions()
    if not pos:
        console.print("No open positions.")
        return
    t = Table(title="positions")
    for col in pos[0]:
        t.add_column(col)
    for p in pos:
        t.add_row(*[str(v) for v in p.values()])
    console.print(t)


if __name__ == "__main__":
    app()
