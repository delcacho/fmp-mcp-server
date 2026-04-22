"""
Insider/congressional/Form 13F-related tools for the FMP MCP server.

Stable endpoints:
- insider-trading/latest
- insider-trading/search
- insider-trading/reporting-name
- senate-latest
- house-latest
- senate-trades
- senate-trades-by-name
- house-trades
- house-trades-by-name
- institutional-ownership/latest
- institutional-ownership/extract
"""
from datetime import datetime
from typing import Any

from src.api.client import fmp_api_request


def _escape_md_cell(value: Any) -> str:
    s = "" if value is None else str(value)
    return s.replace("|", r"\|").replace("\n", " ").strip() or "N/A"


def _validate_page_limit(page: int, limit: int, max_limit: int = 1000) -> str | None:
    if page < 0:
        return "Error: page must be a non-negative integer"
    if not 1 <= limit <= max_limit:
        return f"Error: limit must be between 1 and {max_limit}"
    return None


def _table_for_activity(title: str, rows: list[dict[str, Any]], limit: int) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        f"# {title}",
        f"*Data as of {now}*",
        "",
        "| Date | Symbol | Name | Transaction | Price | Shares |",
        "|------|--------|------|-------------|-------|--------|",
    ]
    for row in rows[:limit]:
        result.append(
            f"| {_escape_md_cell(row.get('transactionDate') or row.get('filingDate') or row.get('date'))} | "
            f"{_escape_md_cell(row.get('symbol'))} | {_escape_md_cell(row.get('reportingName') or row.get('name'))} | "
            f"{_escape_md_cell(row.get('acquisitionOrDisposition') or row.get('type'))} | "
            f"{_escape_md_cell(row.get('price'))} | {_escape_md_cell(row.get('securitiesTransacted') or row.get('amount'))} |"
        )
    return "\n".join(result)


async def get_latest_insider_trading(page: int = 0, limit: int = 100) -> str:
    """Get latest insider trading disclosures."""
    error = _validate_page_limit(page, limit)
    if error:
        return error
    data = await fmp_api_request("insider-trading/latest", {"page": page, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching latest insider trading: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No latest insider trading data found"
    return _table_for_activity("Latest Insider Trading", data, limit)


async def search_insider_trading(symbol: str | None = None, page: int = 0, limit: int = 100) -> str:
    """Search insider trading by symbol/company."""
    error = _validate_page_limit(page, limit)
    if error:
        return error
    params: dict[str, Any] = {"page": page, "limit": limit}
    if symbol:
        params["symbol"] = symbol
    data = await fmp_api_request("insider-trading/search", params)
    if isinstance(data, dict) and "error" in data:
        return f"Error searching insider trading: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No insider trading search results found"
    return _table_for_activity("Insider Trading Search Results", data, limit)


async def search_insider_trading_by_reporting_name(name: str, page: int = 0, limit: int = 100) -> str:
    """Search insider trading by reporting person name."""
    error = _validate_page_limit(page, limit)
    if error:
        return error
    data = await fmp_api_request("insider-trading/reporting-name", {"name": name, "page": page, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error searching insider trading by reporting name: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No insider trading data found for reporting name {name}"
    return _table_for_activity(f"Insider Trading by Reporting Name: {name}", data, limit)


async def get_latest_senate_disclosures(page: int = 0, limit: int = 100) -> str:
    """Get latest Senate financial disclosures."""
    error = _validate_page_limit(page, limit)
    if error:
        return error
    data = await fmp_api_request("senate-latest", {"page": page, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching latest senate disclosures: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No latest senate disclosures found"
    return _table_for_activity("Latest Senate Financial Disclosures", data, limit)


async def get_latest_house_disclosures(page: int = 0, limit: int = 100) -> str:
    """Get latest House financial disclosures."""
    error = _validate_page_limit(page, limit)
    if error:
        return error
    data = await fmp_api_request("house-latest", {"page": page, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching latest house disclosures: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No latest house disclosures found"
    return _table_for_activity("Latest House Financial Disclosures", data, limit)


async def get_senate_trades(symbol: str, limit: int = 100) -> str:
    """Get Senate trades by symbol."""
    if not 1 <= limit <= 1000:
        return "Error: limit must be between 1 and 1000"
    data = await fmp_api_request("senate-trades", {"symbol": symbol, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching senate trades for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No senate trades found for symbol {symbol}"
    return _table_for_activity(f"Senate Trades for {symbol}", data, limit)


async def get_house_trades(symbol: str, limit: int = 100) -> str:
    """Get House trades by symbol."""
    if not 1 <= limit <= 1000:
        return "Error: limit must be between 1 and 1000"
    data = await fmp_api_request("house-trades", {"symbol": symbol, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching house trades for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No house trades found for symbol {symbol}"
    return _table_for_activity(f"House Trades for {symbol}", data, limit)


async def get_senate_trades_by_name(name: str, limit: int = 100) -> str:
    """Get Senate trades by person name."""
    if not 1 <= limit <= 1000:
        return "Error: limit must be between 1 and 1000"
    data = await fmp_api_request("senate-trades-by-name", {"name": name, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching senate trades by name {name}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No senate trades found for name {name}"
    return _table_for_activity(f"Senate Trades by Name: {name}", data, limit)


async def get_house_trades_by_name(name: str, limit: int = 100) -> str:
    """Get House trades by person name."""
    if not 1 <= limit <= 1000:
        return "Error: limit must be between 1 and 1000"
    data = await fmp_api_request("house-trades-by-name", {"name": name, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching house trades by name {name}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No house trades found for name {name}"
    return _table_for_activity(f"House Trades by Name: {name}", data, limit)


async def get_latest_institutional_ownership_filings(page: int = 0, limit: int = 100) -> str:
    """Get latest institutional ownership (Form 13F related) filings."""
    error = _validate_page_limit(page, limit)
    if error:
        return error
    data = await fmp_api_request("institutional-ownership/latest", {"page": page, "limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching institutional ownership filings: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No institutional ownership filings found"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        "# Institutional Ownership Filings (Latest)",
        f"*Data as of {now}*",
        "",
        "| Date | CIK | Filing Type | Link |",
        "|------|-----|-------------|------|",
    ]
    for row in data[:limit]:
        result.append(
            f"| {_escape_md_cell(row.get('filingDate') or row.get('date'))} | {_escape_md_cell(row.get('cik'))} | "
            f"{_escape_md_cell(row.get('formType') or row.get('type'))} | {_escape_md_cell(row.get('link') or row.get('finalLink'))} |"
        )
    return "\n".join(result)


async def get_institutional_ownership_extract(cik: str, year: int, quarter: int) -> str:
    """Extract detailed holdings data from a specific institutional ownership filing."""
    if quarter not in [1, 2, 3, 4]:
        return "Error: quarter must be one of 1, 2, 3, 4"

    data = await fmp_api_request("institutional-ownership/extract", {"cik": cik, "year": year, "quarter": quarter})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching institutional ownership extract for CIK {cik}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No institutional ownership extract found for CIK {cik} year={year} quarter={quarter}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        f"# Institutional Ownership Extract (CIK {cik}, Y{year} Q{quarter})",
        f"*Data as of {now}*",
        "",
        "| Symbol | Name | Shares | Value |",
        "|--------|------|--------|-------|",
    ]
    for row in data[:300]:
        result.append(
            f"| {_escape_md_cell(row.get('symbol'))} | {_escape_md_cell(row.get('nameOfIssuer') or row.get('name'))} | "
            f"{_escape_md_cell(row.get('sharesNumber') or row.get('shares'))} | {_escape_md_cell(row.get('value'))} |"
        )
    return "\n".join(result)
