"""
Economics-related tools for the FMP MCP server.

Stable endpoints:
- treasury-rates
- economic-indicators
- economic-calendar
- market-risk-premium
"""
from datetime import datetime
from typing import Any

from src.api.client import fmp_api_request
from src.tools.statements import format_number


def _escape_md_cell(value: Any) -> str:
    s = "" if value is None else str(value)
    return s.replace("|", r"\|").replace("\n", " ").strip() or "N/A"


async def get_treasury_rates(limit: int = 30) -> str:
    """Get latest treasury rates curve history."""
    if not 1 <= limit <= 5000:
        return "Error: limit must be between 1 and 5000"

    data = await fmp_api_request("treasury-rates", {"limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching treasury rates: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No treasury rates data found"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        "# U.S. Treasury Rates",
        f"*Data as of {now}*",
        "",
        "| Date | 1M | 3M | 6M | 1Y | 2Y | 5Y | 10Y | 30Y |",
        "|------|----|----|----|----|----|----|-----|-----|",
    ]

    for row in data[:limit]:
        result.append(
            f"| {_escape_md_cell(row.get('date'))} | {_escape_md_cell(row.get('month1'))} | {_escape_md_cell(row.get('month3'))} | "
            f"{_escape_md_cell(row.get('month6'))} | {_escape_md_cell(row.get('year1'))} | {_escape_md_cell(row.get('year2'))} | "
            f"{_escape_md_cell(row.get('year5'))} | {_escape_md_cell(row.get('year10'))} | {_escape_md_cell(row.get('year30'))} |"
        )

    return "\n".join(result)


async def get_economic_indicators(name: str, from_date: str | None = None, to_date: str | None = None, limit: int = 100) -> str:
    """Get time series for an economic indicator (e.g., GDP, CPI, unemploymentRate)."""
    if not 1 <= limit <= 5000:
        return "Error: limit must be between 1 and 5000"

    params: dict[str, Any] = {"name": name, "limit": limit}
    if from_date:
        params["from"] = from_date
    if to_date:
        params["to"] = to_date

    data = await fmp_api_request("economic-indicators", params)
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching economic indicators for {name}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No economic indicators found for {name}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        f"# Economic Indicator: {name}",
        f"*Data as of {now}*",
        "",
        "| Date | Name | Value |",
        "|------|------|-------|",
    ]

    for row in data[:limit]:
        result.append(
            f"| {_escape_md_cell(row.get('date'))} | {_escape_md_cell(row.get('name', name))} | {format_number(row.get('value', 'N/A'))} |"
        )

    return "\n".join(result)


async def get_economic_calendar(from_date: str | None = None, to_date: str | None = None, limit: int = 200) -> str:
    """Get economic releases calendar."""
    if not 1 <= limit <= 5000:
        return "Error: limit must be between 1 and 5000"

    params: dict[str, Any] = {"limit": limit}
    if from_date:
        params["from"] = from_date
    if to_date:
        params["to"] = to_date

    data = await fmp_api_request("economic-calendar", params)
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching economic calendar: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No economic calendar events found"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        "# Economic Calendar",
        f"*Data as of {now}*",
        "",
        "| Date | Country | Event | Actual | Previous | Consensus |",
        "|------|---------|-------|--------|----------|-----------|",
    ]

    for row in data[:limit]:
        result.append(
            f"| {_escape_md_cell(row.get('date'))} | {_escape_md_cell(row.get('country'))} | {_escape_md_cell(row.get('event'))} | "
            f"{_escape_md_cell(row.get('actual'))} | {_escape_md_cell(row.get('previous'))} | {_escape_md_cell(row.get('consensus'))} |"
        )

    return "\n".join(result)


async def get_market_risk_premium(limit: int = 30) -> str:
    """Get market risk premium history."""
    if not 1 <= limit <= 5000:
        return "Error: limit must be between 1 and 5000"

    data = await fmp_api_request("market-risk-premium", {"limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching market risk premium: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No market risk premium data found"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        "# Market Risk Premium",
        f"*Data as of {now}*",
        "",
        "| Date | Country | Risk Premium |",
        "|------|---------|--------------|",
    ]

    for row in data[:limit]:
        result.append(
            f"| {_escape_md_cell(row.get('date'))} | {_escape_md_cell(row.get('country'))} | {_escape_md_cell(row.get('totalEquityRiskPremium'))} |"
        )

    return "\n".join(result)
