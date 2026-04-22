"""
Universe-related tools for the FMP MCP server

This module contains tools to query the universe of tickers using the FMP Stable API.

Primary endpoint used (Stable):
- Company Screener (acts as a "universe" with filters + includes sector/industry):
  https://financialmodelingprep.com/stable/company-screener

Optional directory endpoints (Stable):
- https://financialmodelingprep.com/stable/available-exchanges
- https://financialmodelingprep.com/stable/available-countries
- https://financialmodelingprep.com/stable/available-sectors
- https://financialmodelingprep.com/stable/available-industries
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from src.api.client import fmp_api_request


def _to_csv(value: Optional[Union[str, List[str]]]) -> Optional[str]:
    """
    Normalize either a string or list of strings into a comma-separated string.
    Returns None if value is falsy.
    """
    if not value:
        return None

    if isinstance(value, str):
        items = [v.strip() for v in value.split(",") if v.strip()]
    else:
        items = [str(v).strip() for v in value if str(v).strip()]

    return ",".join(items) if items else None


def _escape_md_cell(value: Any) -> str:
    """Escape a value for safe display inside a markdown table cell."""
    s = "" if value is None else str(value)
    return s.replace("|", r"\|").replace("\n", " ").strip() or "N/A"


def _clamp_int(n: int, lo: int, hi: int) -> int:
    try:
        x = int(n)
    except Exception:
        return lo
    return max(lo, min(hi, x))


def _truthy_bool(x: Optional[bool]) -> Optional[bool]:
    if x is None:
        return None
    return bool(x)


async def get_ticker_universe(
    *,
    exchange: Optional[Union[str, List[str]]] = None,
    country: Optional[Union[str, List[str]]] = None,
    sector: Optional[Union[str, List[str]]] = None,
    subsector: Optional[Union[str, List[str]]] = None,
    actively_trading: Optional[bool] = True,
    include_etfs: bool = False,
    include_funds: bool = False,
    limit: int = 1000,
    max_display: int = 200,
    search: Optional[str] = None,
) -> str:
    """
    Query the symbol universe using FMP's stable "company-screener" endpoint, with filters.

    Returns at least:
      - ticker (symbol)
      - exchange
      - company name
      - sector
      - subsector (industry) if available

    Args:
        exchange: Exchange(s) like "NASDAQ" or ["NASDAQ","NYSE"].
                  Sent as 'exchange'. Also mirrored to 'exchangeShortName' for compatibility.
        country: Country code(s) like "US" or ["US","CA"].
        sector: Sector filter(s) like "Technology".
        subsector: Subsector filter(s). FMP typically calls this "industry".
        actively_trading: If not None, passes 'isActivelyTrading' boolean.
        include_etfs: If False, passes isEtf=False (filters out ETFs).
        include_funds: If False, passes isFund=False (filters out funds).
        limit: Max records to request (clamped to [1, 10000]).
        max_display: Max rows to render in the markdown table (clamped to [1, 2000]).
        search: Local post-filter substring match on symbol or company name.

    Returns:
        Markdown response.
    """
    limit = _clamp_int(limit, 1, 10_000)
    max_display = _clamp_int(max_display, 1, 2_000)

    params: Dict[str, Any] = {"limit": limit}

    exchange_csv = _to_csv(exchange)
    if exchange_csv:
        # Docs/examples show `exchange` as a filter param; response often includes `exchangeShortName`.
        # Some examples also use `exchangeShortName` as a request param, so we mirror it.
        params["exchange"] = exchange_csv
        params["exchangeShortName"] = exchange_csv

    country_csv = _to_csv(country)
    if country_csv:
        params["country"] = country_csv

    sector_csv = _to_csv(sector)
    if sector_csv:
        params["sector"] = sector_csv

    subsector_csv = _to_csv(subsector)
    if subsector_csv:
        params["industry"] = subsector_csv  # FMP uses "industry" for subsector-like grouping

    is_act = _truthy_bool(actively_trading)
    if is_act is not None:
        params["isActivelyTrading"] = is_act

    # Conservative defaults: equities only unless explicitly included
    if not include_etfs:
        params["isEtf"] = False
    if not include_funds:
        params["isFund"] = False

    data = await fmp_api_request("company-screener", params)

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching ticker universe: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list):
        return "No universe data returned from FMP (company-screener)."

    # Optional local search filter (case-insensitive substring)
    if search:
        q = search.strip().lower()
        if q:
            filtered: List[Dict[str, Any]] = []
            for row in data:
                sym = str(row.get("symbol", "")).lower()
                name = str(row.get("companyName", row.get("name", ""))).lower()
                if q in sym or q in name:
                    filtered.append(row)
            data = filtered

    total = len(data)
    shown = min(total, max_display)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    filters_used: List[str] = []
    if exchange_csv:
        filters_used.append(f"exchange={exchange_csv}")
    if country_csv:
        filters_used.append(f"country={country_csv}")
    if sector_csv:
        filters_used.append(f"sector={sector_csv}")
    if subsector_csv:
        filters_used.append(f"subsector(industry)={subsector_csv}")
    if is_act is not None:
        filters_used.append(f"isActivelyTrading={is_act}")
    if not include_etfs:
        filters_used.append("isEtf=False")
    if not include_funds:
        filters_used.append("isFund=False")

    filters_line = ", ".join(filters_used) if filters_used else "none"

    result: List[str] = [
        "# Ticker Universe (FMP Company Screener)",
        f"*Data as of {now}*",
        f"**Filters**: {filters_line}",
        f"**Returned**: {total} symbol(s){' (display truncated)' if total > shown else ''}",
        "",
        "| Ticker | Exchange | Company Name | Sector | Subsector (Industry) |",
        "|--------|----------|--------------|--------|----------------------|",
    ]

    for row in data[:shown]:
        symbol = _escape_md_cell(row.get("symbol"))
        exch = _escape_md_cell(row.get("exchangeShortName") or row.get("exchange"))
        company = _escape_md_cell(row.get("companyName") or row.get("name"))
        sec = _escape_md_cell(row.get("sector"))
        ind = _escape_md_cell(row.get("industry") or row.get("subSector") or row.get("subsector"))

        result.append(f"| {symbol} | {exch} | {company} | {sec} | {ind} |")

    if total > shown:
        result.append("")
        result.append(f"Showing first **{shown}** rows. Increase `max_display` (and/or `limit`) to show more.")

    return "\n".join(result)


# Optional helper tools (useful for discoverability in MCP clients)

async def get_available_exchanges() -> str:
    """List exchanges supported by FMP stable API."""
    data = await fmp_api_request("available-exchanges", {})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching available exchanges: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No exchange list returned from FMP."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: List[str] = [
        "# Available Exchanges (FMP)",
        f"*Data as of {now}*",
        "",
        "| Exchange | Code / Short Name |",
        "|----------|-------------------|",
    ]

    for item in data:
        if isinstance(item, str):
            lines.append(f"| {_escape_md_cell(item)} | N/A |")
            continue
        name = item.get("name") or item.get("exchange") or item.get("exchangeName") or "N/A"
        code = item.get("code") or item.get("shortName") or item.get("exchangeShortName") or item.get("short") or "N/A"
        lines.append(f"| {_escape_md_cell(name)} | {_escape_md_cell(code)} |")

    return "\n".join(lines)


async def get_available_countries() -> str:
    """List countries supported by FMP stable API."""
    data = await fmp_api_request("available-countries", {})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching available countries: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No country list returned from FMP."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: List[str] = [
        "# Available Countries (FMP)",
        f"*Data as of {now}*",
        "",
    ]

    if data and isinstance(data[0], str):
        for c in data:
            lines.append(f"- {c}")
        return "\n".join(lines)

    for item in data:
        c = item.get("country") or item.get("code") or item.get("name") or "N/A"
        lines.append(f"- {_escape_md_cell(c)}")

    return "\n".join(lines)


async def get_available_sectors() -> str:
    """List sectors supported by FMP stable API."""
    data = await fmp_api_request("available-sectors", {})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching available sectors: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No sector list returned from FMP."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: List[str] = [
        "# Available Sectors (FMP)",
        f"*Data as of {now}*",
        "",
    ]

    if data and isinstance(data[0], str):
        for s in data:
            lines.append(f"- {s}")
        return "\n".join(lines)

    for item in data:
        s = item.get("sector") or item.get("name") or "N/A"
        lines.append(f"- {_escape_md_cell(s)}")

    return "\n".join(lines)


async def get_available_industries() -> str:
    """List industries (subsectors) supported by FMP stable API."""
    data = await fmp_api_request("available-industries", {})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching available industries: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No industry list returned from FMP."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: List[str] = [
        "# Available Industries / Subsectors (FMP)",
        f"*Data as of {now}*",
        "",
    ]

    if data and isinstance(data[0], str):
        for i in data:
            lines.append(f"- {i}")
        return "\n".join(lines)

    for item in data:
        i = item.get("industry") or item.get("name") or "N/A"
        lines.append(f"- {_escape_md_cell(i)}")

    return "\n".join(lines)
