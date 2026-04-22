"""
Fundamentals-related tools for the FMP MCP server.

This module exposes additional fundamentals endpoints from the FMP stable API:
- ratios
- ratios-ttm
- key-metrics
- key-metrics-ttm
- financial-growth
- latest-financial-statements
- enterprise-values
- as-reported-financial-statements
"""
from datetime import datetime
from typing import Any, Dict, List

from src.api.client import fmp_api_request
from src.tools.statements import format_number


def _escape_md_cell(value: Any) -> str:
    s = "" if value is None else str(value)
    return s.replace("|", r"\|").replace("\n", " ").strip() or "N/A"


def _validate_limit(limit: int, max_limit: int = 1000) -> str | None:
    if not 1 <= limit <= max_limit:
        return f"Error: limit must be between 1 and {max_limit}"
    return None


def _validate_period(period: str) -> str | None:
    if period not in ["annual", "quarter"]:
        return "Error: period must be 'annual' or 'quarter'"
    return None


def _format_metric_rows(items: List[Dict[str, Any]], title: str, limit: int) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = [
        f"# {title}",
        f"*Data as of {now}*",
        "",
        "| Date | Metric | Value |",
        "|------|--------|-------|",
    ]

    if not items:
        return "\n".join([f"# {title}", "No data found"])

    metric_entry = items[0]
    date_value = metric_entry.get("date", "N/A")

    skip = {"symbol", "date", "period", "calendarYear", "fillingDate", "acceptedDate", "cik"}
    count = 0
    for key, value in metric_entry.items():
        if key in skip or value in (None, "", [], {}):
            continue
        label = "".join(" " + c if c.isupper() else c for c in key).strip().title()
        display = format_number(value) if isinstance(value, (int, float)) else _escape_md_cell(value)
        rows.append(f"| {date_value} | {label} | {display} |")
        count += 1
        if count >= limit:
            break

    return "\n".join(rows)


async def get_financial_ratios(symbol: str, period: str = "annual", limit: int = 5) -> str:
    """Get financial ratios for a symbol."""
    error = _validate_period(period)
    if error:
        return error
    error = _validate_limit(limit, 120)
    if error:
        return error

    data = await fmp_api_request("ratios", {"symbol": symbol, "period": period, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching financial ratios for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No financial ratios found for symbol {symbol}"

    return _format_metric_rows(data, f"Financial Ratios for {symbol} ({period})", 80)


async def get_financial_ratios_ttm(symbol: str) -> str:
    """Get trailing-12-month financial ratios for a symbol."""
    data = await fmp_api_request("ratios-ttm", {"symbol": symbol})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching TTM financial ratios for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No TTM financial ratios found for symbol {symbol}"

    return _format_metric_rows(data, f"Financial Ratios TTM for {symbol}", 80)


async def get_key_metrics(symbol: str, period: str = "annual", limit: int = 5) -> str:
    """Get key metrics for a symbol."""
    error = _validate_period(period)
    if error:
        return error
    error = _validate_limit(limit, 120)
    if error:
        return error

    data = await fmp_api_request("key-metrics", {"symbol": symbol, "period": period, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching key metrics for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No key metrics found for symbol {symbol}"

    return _format_metric_rows(data, f"Key Metrics for {symbol} ({period})", 80)


async def get_key_metrics_ttm(symbol: str) -> str:
    """Get trailing-12-month key metrics for a symbol."""
    data = await fmp_api_request("key-metrics-ttm", {"symbol": symbol})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching TTM key metrics for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No TTM key metrics found for symbol {symbol}"

    return _format_metric_rows(data, f"Key Metrics TTM for {symbol}", 80)


async def get_financial_growth(symbol: str, period: str = "annual", limit: int = 5) -> str:
    """Get financial statement growth metrics for a symbol."""
    error = _validate_period(period)
    if error:
        return error
    error = _validate_limit(limit, 120)
    if error:
        return error

    data = await fmp_api_request("financial-growth", {"symbol": symbol, "period": period, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching financial growth for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No financial growth data found for symbol {symbol}"

    return _format_metric_rows(data, f"Financial Growth for {symbol} ({period})", 80)


async def get_latest_financial_statements(page: int = 0, limit: int = 50) -> str:
    """Get latest financial statements feed across companies."""
    if page < 0:
        return "Error: page must be a non-negative integer"
    error = _validate_limit(limit, 250)
    if error:
        return error

    data = await fmp_api_request("latest-financial-statements", {"page": page, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching latest financial statements: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No latest financial statements found"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        "# Latest Financial Statements",
        f"*Data as of {now}*",
        "",
        "| Symbol | Date | Period | Fiscal Year | Filing Date |",
        "|--------|------|--------|-------------|-------------|",
    ]

    for row in data:
        result.append(
            f"| {_escape_md_cell(row.get('symbol'))} | {_escape_md_cell(row.get('date'))} | "
            f"{_escape_md_cell(row.get('period'))} | {_escape_md_cell(row.get('fiscalYear'))} | "
            f"{_escape_md_cell(row.get('filingDate'))} |"
        )

    return "\n".join(result)


async def get_enterprise_values(symbol: str, period: str = "annual", limit: int = 5) -> str:
    """Get enterprise value history for a symbol."""
    error = _validate_period(period)
    if error:
        return error
    error = _validate_limit(limit, 120)
    if error:
        return error

    data = await fmp_api_request("enterprise-values", {"symbol": symbol, "period": period, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching enterprise values for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No enterprise values found for symbol {symbol}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        f"# Enterprise Values for {symbol} ({period})",
        f"*Data as of {now}*",
        "",
        "| Date | Stock Price | Number of Shares | Market Cap | Enterprise Value |",
        "|------|-------------|------------------|------------|------------------|",
    ]

    for row in data:
        result.append(
            f"| {_escape_md_cell(row.get('date'))} | {format_number(row.get('stockPrice', 'N/A'))} | "
            f"{format_number(row.get('numberOfShares', 'N/A'))} | {format_number(row.get('marketCapitalization', 'N/A'))} | "
            f"{format_number(row.get('enterpriseValue', 'N/A'))} |"
        )

    return "\n".join(result)


async def get_as_reported_financial_statements(symbol: str, period: str = "annual", limit: int = 5) -> str:
    """Get as-reported financial statements for a symbol."""
    error = _validate_period(period)
    if error:
        return error
    error = _validate_limit(limit, 120)
    if error:
        return error

    data = await fmp_api_request("as-reported-financial-statements", {"symbol": symbol, "period": period, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching as-reported statements for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No as-reported financial statements found for symbol {symbol}"

    return _format_metric_rows(data, f"As Reported Financial Statements for {symbol} ({period})", 120)
