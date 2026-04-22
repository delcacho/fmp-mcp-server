"""
Company-related tools for the FMP MCP server

This module contains tools related to the Company section of the Financial Modeling Prep API:

Profile:
- https://financialmodelingprep.com/stable/profile?symbol=AAPL

Company notes:
- https://financialmodelingprep.com/stable/company-notes?symbol=AAPL

Company news (by symbol):
- https://financialmodelingprep.com/stable/news/stock?symbols=AAPL

Earnings call transcripts:
- https://financialmodelingprep.com/stable/earning-call-transcript?symbol=AAPL&year=2020&quarter=3
- https://financialmodelingprep.com/stable/earning-call-transcript-dates?symbol=AAPL

SEC filings (by symbol):
- https://financialmodelingprep.com/stable/sec-filings-search/symbol?symbol=AAPL&from=2024-01-01&to=2024-03-01&page=0&limit=100
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
import re
import html as html_lib

import httpx

from src.api.client import fmp_api_request


# -----------------------
# Helpers
# -----------------------

def format_number(value: Any) -> str:
    """Format a number with commas, or return as-is if not a number."""
    if isinstance(value, (int, float)):
        return f"{value:,}"
    return str(value)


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


def _strip_html_to_text(raw: str) -> str:
    """
    Very lightweight HTML -> text conversion (no extra deps).
    Good enough for SEC filing pages and transcript HTML variants.
    """
    if not raw:
        return ""

    # remove script/style blocks
    raw = re.sub(r"(?is)<script.*?>.*?</script>", " ", raw)
    raw = re.sub(r"(?is)<style.*?>.*?</style>", " ", raw)

    # replace <br> and </p> with newlines
    raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?i)</p\s*>", "\n\n", raw)

    # strip remaining tags
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)

    # unescape entities
    raw = html_lib.unescape(raw)

    # normalize whitespace, keep newlines
    raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
    raw = re.sub(r"\n{3,}", "\n\n", raw)

    return raw.strip()


def _truncate(text: str, max_chars: int) -> str:
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "\n\n... (truncated) ..."


# -----------------------
# Existing tools
# -----------------------

async def get_company_profile(symbol: str) -> str:
    """
    Get detailed profile information for a company.

    Args:
        symbol: Stock ticker symbol (e.g., AAPL, MSFT, TSLA)

    Returns:
        Detailed company profile information
    """
    data = await fmp_api_request("profile", {"symbol": symbol})

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching profile for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list) or len(data) == 0:
        return f"No profile data found for symbol {symbol}"

    profile = data[0]

    result = [
        f"# {profile.get('companyName', 'Unknown Company')} ({profile.get('symbol', 'Unknown')})",
        f"**Sector**: {profile.get('sector', 'N/A')}",
        f"**Industry**: {profile.get('industry', 'N/A')}",
        f"**CEO**: {profile.get('ceo', 'N/A')}",
        f"**Description**: {profile.get('description', 'N/A')}",
        "",
        "## Financial Overview",
        f"**Market Cap**: ${format_number(profile.get('mktCap', 'N/A'))}",
        f"**Price**: ${format_number(profile.get('price', 'N/A'))}",
        f"**Beta**: {profile.get('beta', 'N/A')}",
        f"**Volume Average**: {format_number(profile.get('volAvg', 'N/A'))}",
        f"**DCF**: ${profile.get('dcf', 'N/A')}",
        "",
        "## Key Metrics",
        f"**P/E Ratio**: {profile.get('pe', 'N/A')}",
        f"**EPS**: ${profile.get('eps', 'N/A')}",
        f"**ROE**: {profile.get('roe', 'N/A')}",
        f"**ROA**: {profile.get('roa', 'N/A')}",
        f"**Revenue Per Share**: ${profile.get('revenuePerShare', 'N/A')}",
        "",
        "## Additional Information",
        f"**Website**: {profile.get('website', 'N/A')}",
        f"**Exchange**: {profile.get('exchange', 'N/A')}",
        f"**Founded / IPO Date**: {profile.get('ipoDate', 'N/A')}",
    ]

    return "\n".join(result)


async def get_company_notes(symbol: str) -> str:
    """
    Get detailed information about company-issued notes

    Args:
        symbol: Stock ticker symbol (e.g., AAPL, MSFT, TSLA)

    Returns:
        Information about company notes and debt instruments
    """
    data = await fmp_api_request("company-notes", {"symbol": symbol})

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching company notes for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list) or len(data) == 0:
        return f"No company notes data found for symbol {symbol}"

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = [
        f"# Company Notes for {symbol}",
        f"*Data as of {current_time}*",
        "",
        "| Title | CIK | Exchange | CUSIP | ISIN | Currency | Type | Status |",
        "|-------|-----|----------|-------|------|----------|------|--------|",
    ]

    for note in data:
        title = _escape_md_cell(note.get("title", "N/A"))
        cik = _escape_md_cell(note.get("cik", "N/A"))
        exchange = _escape_md_cell(note.get("exchange", "N/A"))
        cusip = _escape_md_cell(note.get("cusip", "N/A"))
        isin = _escape_md_cell(note.get("isin", "N/A"))
        currency = _escape_md_cell(note.get("currency", "N/A"))
        note_type = _escape_md_cell(note.get("type", "N/A"))
        status = _escape_md_cell(note.get("status", "N/A"))

        result.append(f"| {title} | {cik} | {exchange} | {cusip} | {isin} | {currency} | {note_type} | {status} |")

    result.append("\n## Detailed Note Information")

    for i, note in enumerate(data, 1):
        title = note.get("title", "N/A")
        result.append(f"\n### {i}. {title}")

        description = note.get("description", "No description available")
        result.append(f"**Description**: {description}")

        maturity_date = note.get("maturityDate")
        if maturity_date:
            result.append(f"**Maturity Date**: {maturity_date}")

        interest_rate = note.get("interestRate")
        if interest_rate:
            result.append(f"**Interest Rate**: {interest_rate}%")

        face_value = note.get("faceValue")
        if face_value:
            result.append(f"**Face Value**: {face_value}")

        issue_date = note.get("issueDate")
        if issue_date:
            result.append(f"**Issue Date**: {issue_date}")

        skip = {
            "title", "cik", "exchange", "cusip", "isin", "currency", "type", "status",
            "description", "maturityDate", "interestRate", "faceValue", "issueDate",
        }
        for key, value in note.items():
            if key in skip or value in (None, "", [], {}):
                continue
            display_key = "".join(" " + ch if ch.isupper() else ch for ch in key).strip().title()
            result.append(f"**{display_key}**: {value}")

    return "\n".join(result)


# -----------------------
# New tools: News
# -----------------------

async def get_company_news(symbol: str, limit: int = 20, page: Optional[int] = None) -> str:
    """
    Get company-specific news articles.

    Endpoint (Stable):
      /news/stock?symbols=AAPL

    Args:
        symbol: Stock ticker (e.g., AAPL)
        limit: Max articles to return (best-effort; some endpoints may ignore)
        page: Optional page (best-effort; some endpoints may ignore)

    Returns:
        Markdown with a table of articles and brief details.
    """
    limit = _clamp_int(limit, 1, 100)

    params: Dict[str, Any] = {"symbols": symbol}
    # Some FMP news endpoints support these; harmless if ignored.
    if limit is not None:
        params["limit"] = limit
    if page is not None:
        params["page"] = _clamp_int(page, 0, 10_000)

    data = await fmp_api_request("news/stock", params)

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching news for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list):
        return f"No news data found for symbol {symbol}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result: List[str] = [
        f"# Company News for {symbol}",
        f"*Data as of {now}*",
        "",
        "| Published | Source | Title | URL |",
        "|----------|--------|-------|-----|",
    ]

    for item in data[:limit]:
        published = _escape_md_cell(item.get("publishedDate") or item.get("date"))
        site = _escape_md_cell(item.get("site") or item.get("source"))
        title = _escape_md_cell(item.get("title"))
        url = _escape_md_cell(item.get("url") or item.get("link"))
        result.append(f"| {published} | {site} | {title} | {url} |")

    # Add a short detail section
    result.append("\n## Article Snippets")
    for i, item in enumerate(data[: min(limit, 10)], 1):
        title = item.get("title") or "N/A"
        published = item.get("publishedDate") or item.get("date") or "N/A"
        snippet = item.get("text") or item.get("content") or item.get("snippet") or ""
        snippet = _truncate(_strip_html_to_text(str(snippet)), 600) if snippet else "N/A"
        url = item.get("url") or item.get("link") or "N/A"

        result.append(f"\n### {i}. {title}")
        result.append(f"**Published**: {published}")
        result.append(f"**URL**: {url}")
        result.append(f"**Snippet**: {snippet}")

    return "\n".join(result)


# -----------------------
# New tools: Earnings call transcripts
# -----------------------

async def get_company_earnings_transcript(
    symbol: str,
    year: int,
    quarter: int,
    max_chars: int = 12000,
) -> str:
    """
    Get the full earnings call transcript for a given year/quarter.

    Endpoint (Stable):
      /earning-call-transcript?symbol=AAPL&year=2020&quarter=3
    """
    quarter = _clamp_int(quarter, 1, 4)
    year = _clamp_int(year, 1900, 2100)
    max_chars = _clamp_int(max_chars, 500, 200_000)

    data = await fmp_api_request(
        "earning-call-transcript",
        {"symbol": symbol, "year": year, "quarter": quarter},
    )

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching earnings transcript for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list):
        return f"No earnings transcript found for {symbol} (year={year}, quarter={quarter})"

    t = data[0] if data else {}
    date = t.get("date") or t.get("publishedDate") or "N/A"
    content = t.get("content") or t.get("text") or ""
    content_text = _strip_html_to_text(str(content))
    content_text = _truncate(content_text, max_chars) if content_text else "N/A"

    result = [
        f"# Earnings Call Transcript: {symbol} (Y{year} Q{quarter})",
        f"**Date**: {date}",
        "",
        "```text",
        content_text,
        "```",
    ]
    return "\n".join(result)


async def get_company_transcript_dates(symbol: str) -> str:
    """
    List available transcript dates for a symbol.

    Endpoint (Stable):
      /earning-call-transcript-dates?symbol=AAPL
    """
    data = await fmp_api_request("earning-call-transcript-dates", {"symbol": symbol})

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching transcript dates for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list):
        return f"No transcript dates found for {symbol}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result: List[str] = [
        f"# Transcript Dates for {symbol}",
        f"*Data as of {now}*",
        "",
        "| Year | Quarter | Date |",
        "|------|---------|------|",
    ]

    for row in data:
        y = _escape_md_cell(row.get("year"))
        q = _escape_md_cell(row.get("quarter"))
        d = _escape_md_cell(row.get("date"))
        result.append(f"| {y} | {q} | {d} |")

    return "\n".join(result)


# -----------------------
# New tools: SEC filings + SEC form text
# -----------------------

async def get_company_sec_filings(
    symbol: str,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    page: int = 0,
    limit: int = 100,
) -> str:
    """
    List SEC filings for a company symbol.

    Endpoint (Stable):
      /sec-filings-search/symbol?symbol=AAPL&from=YYYY-MM-DD&to=YYYY-MM-DD&page=0&limit=100
    """
    limit = _clamp_int(limit, 1, 1000)
    page = _clamp_int(page, 0, 100_000)

    # default: last 2 years
    if not to_date:
        to_date = datetime.now().strftime("%Y-%m-%d")
    if not from_date:
        from_date = (datetime.now() - timedelta(days=365 * 2)).strftime("%Y-%m-%d")

    data = await fmp_api_request(
        "sec-filings-search/symbol",
        {"symbol": symbol, "from": from_date, "to": to_date, "page": page, "limit": limit},
    )

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching SEC filings for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list):
        return f"No SEC filings found for {symbol} (from={from_date}, to={to_date})"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result: List[str] = [
        f"# SEC Filings for {symbol}",
        f"*Data as of {now}*",
        f"**Range**: {from_date} → {to_date}",
        "",
        "| Filing Date | Form Type | CIK | Accession | Link |",
        "|------------|-----------|-----|-----------|------|",
    ]

    for row in data:
        filing_date = _escape_md_cell(row.get("filingDate") or row.get("date"))
        form_type = _escape_md_cell(row.get("type") or row.get("formType"))
        cik = _escape_md_cell(row.get("cik"))
        accession = _escape_md_cell(row.get("accessionNumber"))
        link = _escape_md_cell(row.get("finalLink") or row.get("link") or row.get("url"))
        result.append(f"| {filing_date} | {form_type} | {cik} | {accession} | {link} |")

    return "\n".join(result)


async def get_sec_form_text(
    symbol: str,
    form_type: str = "10-K",
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    filing_index: int = 0,
    max_chars: int = 12000,
) -> str:
    """
    Fetch the *text* of an SEC form by:
      1) searching filings via FMP 'sec-filings-search/symbol'
      2) selecting a filing (matching form_type)
      3) downloading the filing from its direct SEC link (finalLink/link)
      4) returning extracted text (truncated)

    Args:
        symbol: Stock symbol (e.g., AAPL)
        form_type: e.g., "10-K", "10-Q", "8-K"
        from_date/to_date: date range for the filing search (YYYY-MM-DD). Defaults last 5 years.
        filing_index: which matching filing to fetch (0 = most recent in returned order)
        max_chars: truncate returned text to this many characters

    Returns:
        Markdown with filing metadata + extracted text.
    """
    filing_index = _clamp_int(filing_index, 0, 10_000)
    max_chars = _clamp_int(max_chars, 500, 200_000)

    if not to_date:
        to_date = datetime.now().strftime("%Y-%m-%d")
    if not from_date:
        from_date = (datetime.now() - timedelta(days=365 * 5)).strftime("%Y-%m-%d")

    filings = await fmp_api_request(
        "sec-filings-search/symbol",
        {"symbol": symbol, "from": from_date, "to": to_date, "page": 0, "limit": 200},
    )

    if isinstance(filings, dict) and "error" in filings:
        return f"Error fetching SEC filings for {symbol}: {filings.get('message', 'Unknown error')}"

    if not filings or not isinstance(filings, list):
        return f"No SEC filings found for {symbol} (from={from_date}, to={to_date})"

    # filter by form type
    target = form_type.strip().upper()
    matches: List[Dict[str, Any]] = []
    for row in filings:
        ft = (row.get("type") or row.get("formType") or "").strip().upper()
        if ft == target:
            matches.append(row)

    if not matches:
        return f"No SEC filings of type {target} found for {symbol} (from={from_date}, to={to_date})"

    if filing_index >= len(matches):
        return f"filing_index={filing_index} is out of range; only {len(matches)} filing(s) matched {target}."

    chosen = matches[filing_index]
    filing_date = chosen.get("filingDate") or chosen.get("date") or "N/A"
    cik = chosen.get("cik") or "N/A"
    accession = chosen.get("accessionNumber") or "N/A"
    url = chosen.get("finalLink") or chosen.get("link") or chosen.get("url")

    if not url:
        return f"Matched filing found, but no downloadable link was provided by FMP for {symbol} {target} on {filing_date}."

    # Download the SEC filing text/html
    headers = {
        # SEC likes having a reasonable UA; keep it explicit.
        "User-Agent": "FMP-MCP-Server (sec-form-text; contact: dev)",
        "Accept": "text/html,application/xhtml+xml,text/plain,*/*",
    }

    try:
        async with httpx.AsyncClient(timeout=60.0, headers=headers, follow_redirects=True) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            raw = resp.text
    except httpx.HTTPError as e:
        return f"Error downloading SEC filing from link: {e}"

    text = _strip_html_to_text(raw)
    text = _truncate(text, max_chars) if text else "N/A"

    result = [
        f"# SEC Form Text: {symbol} {target}",
        f"**Filing Date**: {filing_date}",
        f"**CIK**: {cik}",
        f"**Accession**: {accession}",
        f"**Source**: {url}",
        "",
        "```text",
        text,
        "```",
    ]
    return "\n".join(result)
