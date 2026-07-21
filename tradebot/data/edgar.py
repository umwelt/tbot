"""SEC EDGAR provider — free, official, no API key. US-listed companies only.

Endpoints used:
- https://www.sec.gov/files/company_tickers.json          (symbol -> CIK)
- https://data.sec.gov/submissions/CIK##########.json      (recent filings)
- https://data.sec.gov/api/xbrl/companyfacts/CIK#######.json (XBRL fundamentals)

SEC fair-access rules: identify yourself via User-Agent, stay under 10 req/s.
"""

from __future__ import annotations

import functools
import time
from typing import Any

import requests

from tradebot import config

_last_request = 0.0


def _headers() -> dict[str, str]:
    ua = config.get("data", "edgar_user_agent", default="tradebot contact@example.com")
    return {"User-Agent": ua, "Accept-Encoding": "gzip, deflate"}


def _get(url: str) -> Any:
    global _last_request
    wait = 0.15 - (time.time() - _last_request)
    if wait > 0:
        time.sleep(wait)
    resp = requests.get(url, headers=_headers(), timeout=30)
    _last_request = time.time()
    resp.raise_for_status()
    return resp.json()


@functools.lru_cache(maxsize=1)
def _ticker_map() -> dict[str, dict[str, Any]]:
    data = _get("https://www.sec.gov/files/company_tickers.json")
    return {v["ticker"].upper(): v for v in data.values()}


def cik_for_symbol(symbol: str) -> int | None:
    entry = _ticker_map().get(symbol.upper())
    return entry["cik_str"] if entry else None


def recent_filings(symbol: str, forms: tuple[str, ...] = ("10-K", "10-Q", "8-K", "4", "SC 13D", "SC 13G"), limit: int = 15) -> list[dict[str, Any]]:
    cik = cik_for_symbol(symbol)
    if cik is None:
        return []
    data = _get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    recent = data.get("filings", {}).get("recent", {})
    out = []
    for form, date, accession, doc in zip(
        recent.get("form", []), recent.get("filingDate", []),
        recent.get("accessionNumber", []), recent.get("primaryDocument", []),
    ):
        if form in forms:
            acc = accession.replace("-", "")
            out.append({
                "form": form,
                "date": date,
                "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}",
            })
        if len(out) >= limit:
            break
    return out


def insider_activity(symbol: str, limit: int = 10) -> list[dict[str, Any]]:
    """Recent Form 4 (insider buy/sell) filings."""
    return recent_filings(symbol, forms=("4",), limit=limit)


def company_facts(symbol: str) -> dict[str, Any]:
    """XBRL company facts — every reported financial concept, point-in-time."""
    cik = cik_for_symbol(symbol)
    if cik is None:
        return {}
    return _get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json")


def fact_series(facts: dict[str, Any], concept: str, unit: str = "USD", limit: int = 8) -> list[dict[str, Any]]:
    """Extract an annual series (10-K values) for a us-gaap concept, e.g. 'Revenues'."""
    node = facts.get("facts", {}).get("us-gaap", {}).get(concept)
    if not node:
        return []
    values = node.get("units", {}).get(unit, [])
    annual = [v for v in values if v.get("form") == "10-K" and v.get("fp") == "FY"]
    seen: dict[str, dict[str, Any]] = {}
    for v in annual:
        seen[v.get("fy")] = {"fy": v.get("fy"), "end": v.get("end"), "val": v.get("val")}
    return sorted(seen.values(), key=lambda x: x["fy"] or 0)[-limit:]
