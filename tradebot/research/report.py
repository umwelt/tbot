"""Assemble the full per-symbol research report (markdown).

Pipeline: profile → leadership → owners/insiders → news → fundamentals (EDGAR)
→ valuation → technical read. Each section degrades gracefully if a source fails.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from tradebot import config
from tradebot.data import edgar, yahoo
from tradebot.signals import technicals
from tradebot.valuation import ratios


def _fmt(v: Any) -> str:
    if v is None:
        return "n/a"
    if isinstance(v, float):
        if abs(v) >= 1e9:
            return f"{v / 1e9:,.2f}B"
        if abs(v) >= 1e6:
            return f"{v / 1e6:,.2f}M"
        if abs(v) < 1:
            return f"{v:.2%}" if abs(v) <= 1 else f"{v:.2f}"
        return f"{v:,.2f}"
    if isinstance(v, int) and abs(v) >= 1e6:
        return f"{v / 1e9:,.2f}B" if abs(v) >= 1e9 else f"{v / 1e6:,.2f}M"
    return str(v)


def build(symbol: str, status=print) -> tuple[str, dict]:
    """Returns (markdown, context). `status` is a progress callback."""
    sections: list[str] = []
    ctx: dict[str, Any] = {"symbol": symbol}

    status("Fetching profile…")
    profile = yahoo.get_profile(symbol)
    ctx["profile"] = profile
    name = profile.get("longName") or symbol
    sections.append(f"# {name} ({symbol.upper()}) — Research Report")
    sections.append(f"_Generated {dt.date.today().isoformat()} · data: Yahoo Finance, SEC EDGAR · not financial advice_")

    sections.append("\n## Company")
    sections.append(f"**Sector:** {profile.get('sector')} · **Industry:** {profile.get('industry')} · "
                    f"**Country:** {profile.get('country')} · **Employees:** {_fmt(profile.get('fullTimeEmployees'))}")
    summary = profile.get("longBusinessSummary") or ""
    sections.append(summary[:1200] + ("…" if len(summary) > 1200 else ""))
    sections.append(f"\n**Market cap:** {_fmt(profile.get('marketCap'))} {profile.get('currency') or ''} · "
                    f"**Price:** {_fmt(profile.get('currentPrice'))} · "
                    f"**52w range:** {_fmt(profile.get('fiftyTwoWeekLow'))}–{_fmt(profile.get('fiftyTwoWeekHigh'))}")

    status("Fetching leadership…")
    officers = yahoo.get_officers(symbol)
    if officers:
        sections.append("\n## Leadership")
        for o in officers[:8]:
            pay = f" · pay {_fmt(o['totalPay'])}" if o.get("totalPay") else ""
            sections.append(f"- **{o['name']}** — {o['title']}{pay}")

    status("Fetching ownership & insiders…")
    sections.append("\n## Ownership")
    ins = profile.get("heldPercentInsiders")
    inst = profile.get("heldPercentInstitutions")
    short = profile.get("shortPercentOfFloat")
    sections.append(f"Insiders: {_fmt(ins)} · Institutions: {_fmt(inst)} · Short % of float: {_fmt(short)}")
    holders = yahoo.get_holders(symbol)
    top = holders.get("institutional")
    if top is not None:
        sections.append("\n**Top institutional holders:**\n")
        cols = [c for c in ["Holder", "pctHeld", "Shares", "Value"] if c in top.columns]
        sections.append(top[cols].head(8).to_markdown(index=False))

    filings = edgar.insider_activity(symbol, limit=8)
    if filings:
        sections.append("\n**Recent insider filings (SEC Form 4):**\n")
        for f in filings:
            sections.append(f"- {f['date']} — [Form {f['form']}]({f['url']})")
    big_filings = edgar.recent_filings(symbol, forms=("10-K", "10-Q", "8-K"), limit=6)
    if big_filings:
        sections.append("\n**Recent company filings:**\n")
        for f in big_filings:
            sections.append(f"- {f['date']} — [{f['form']}]({f['url']})")

    status("Fetching news…")
    news = yahoo.get_news(symbol)
    if news:
        sections.append("\n## Recent news")
        for n in news:
            t = n.get("title") or "untitled"
            link = f"[{t}]({n['url']})" if n.get("url") else t
            sections.append(f"- {link} — {n.get('publisher') or '?'}")

    status("Fetching fundamentals (SEC XBRL)…")
    facts = {}
    try:
        facts = edgar.company_facts(symbol)
    except Exception:
        pass
    if facts:
        sections.append("\n## Fundamentals trend (10-K, SEC XBRL)")
        for concept, label in [
            ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenue"),
            ("Revenues", "Revenue (alt)"),
            ("NetIncomeLoss", "Net income"),
            ("Assets", "Total assets"),
            ("StockholdersEquity", "Equity"),
        ]:
            series = edgar.fact_series(facts, concept)
            if series:
                line = " · ".join(f"FY{s['fy']}: {_fmt(float(s['val']))}" for s in series[-5:])
                sections.append(f"- **{label}:** {line}")

    status("Valuation…")
    sections.append("\n## Valuation")
    rs = ratios.ratio_summary(profile)
    sections.append("\n".join(f"- **{k}:** {_fmt(v)}" for k, v in rs.items()))
    dcf = ratios.simple_dcf(profile)
    ctx["dcf"] = dcf
    if dcf:
        sections.append(f"\n**Simple DCF:** fair value ≈ {_fmt(dcf['fair_value_per_share'])} vs price {_fmt(dcf['current_price'])} "
                        f"→ upside {_fmt(dcf['upside_pct'])} "
                        f"(growth {dcf['assumed_growth']:.1%}, discount {dcf['discount_rate']:.1%})")
    else:
        sections.append("\n_Simple DCF unavailable (missing FCF or share data)._")
    analyst = profile.get("recommendationKey")
    if analyst:
        sections.append(f"\n**Street view:** {analyst} · mean target {_fmt(profile.get('targetMeanPrice'))} "
                        f"({profile.get('numberOfAnalystOpinions')} analysts)")

    status("Technical read…")
    prices = yahoo.get_prices(symbol)
    ctx["prices"] = prices
    df = technicals.enrich(prices)
    read = technicals.current_read(df)
    ctx["technical"] = read
    sections.append("\n## Technical position")
    sections.append(f"- **Close:** {read['close']} · **Trend:** {read['trend']} · **Momentum (MACD):** {read['momentum']} · "
                    f"**RSI:** {read['rsi']} ({read['rsi_state']})")
    sections.append(f"- **Stance:** {read['stance']}")
    sections.append(f"- **Mechanical levels:** entry {read['suggested_entry']} · stop {read['suggested_stop']} · "
                    f"target {read['suggested_target']} (2×/3× ATR)")

    return "\n".join(sections) + "\n", ctx


def save(symbol: str, markdown: str) -> Path:
    out_dir = Path(config.get("reports_dir", default="reports"))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{symbol.upper()}_{dt.date.today().isoformat()}.md"
    path.write_text(markdown)
    return path
