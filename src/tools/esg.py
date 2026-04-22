"""
ESG-related tools for the FMP MCP server.

Stable endpoints:
- esg-disclosures
- esg-ratings
- esg-benchmark
"""
from datetime import datetime
from typing import Any

from src.api.client import fmp_api_request


def _escape_md_cell(value: Any) -> str:
    s = "" if value is None else str(value)
    return s.replace("|", r"\|").replace("\n", " ").strip() or "N/A"


async def get_esg_disclosures(symbol: str) -> str:
    """Get ESG disclosures for a symbol."""
    data = await fmp_api_request("esg-disclosures", {"symbol": symbol})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching ESG disclosures for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No ESG disclosures found for symbol {symbol}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        f"# ESG Disclosures for {symbol}",
        f"*Data as of {now}*",
        "",
        "| Date | Environmental | Social | Governance | ESG Disclosure Score |",
        "|------|---------------|--------|------------|----------------------|",
    ]

    for row in data:
        result.append(
            f"| {_escape_md_cell(row.get('date'))} | {_escape_md_cell(row.get('environmentalScore'))} | "
            f"{_escape_md_cell(row.get('socialScore'))} | {_escape_md_cell(row.get('governanceScore'))} | "
            f"{_escape_md_cell(row.get('ESGScore') or row.get('esgScore'))} |"
        )

    return "\n".join(result)


async def get_esg_ratings(symbol: str) -> str:
    """Get ESG ratings for a symbol."""
    data = await fmp_api_request("esg-ratings", {"symbol": symbol})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching ESG ratings for {symbol}: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return f"No ESG ratings found for symbol {symbol}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        f"# ESG Ratings for {symbol}",
        f"*Data as of {now}*",
        "",
        "| Date | ESG Score | Environment | Social | Governance | Controversy |",
        "|------|-----------|-------------|--------|------------|-------------|",
    ]

    for row in data:
        result.append(
            f"| {_escape_md_cell(row.get('date'))} | {_escape_md_cell(row.get('esgScore') or row.get('ESGScore'))} | "
            f"{_escape_md_cell(row.get('environmentalScore'))} | {_escape_md_cell(row.get('socialScore'))} | "
            f"{_escape_md_cell(row.get('governanceScore'))} | {_escape_md_cell(row.get('controversyScore'))} |"
        )

    return "\n".join(result)


async def get_esg_benchmark(limit: int = 100) -> str:
    """Get ESG benchmark comparison data."""
    if not 1 <= limit <= 5000:
        return "Error: limit must be between 1 and 5000"

    data = await fmp_api_request("esg-benchmark", {"limit": limit})
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching ESG benchmark: {data.get('message', 'Unknown error')}"
    if not data or not isinstance(data, list):
        return "No ESG benchmark data found"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = [
        "# ESG Benchmark Comparison",
        f"*Data as of {now}*",
        "",
        "| Symbol | Company | ESG Score | Industry |",
        "|--------|---------|-----------|----------|",
    ]

    for row in data[:limit]:
        result.append(
            f"| {_escape_md_cell(row.get('symbol'))} | {_escape_md_cell(row.get('companyName') or row.get('name'))} | "
            f"{_escape_md_cell(row.get('esgScore') or row.get('ESGScore'))} | {_escape_md_cell(row.get('industry'))} |"
        )

    return "\n".join(result)
