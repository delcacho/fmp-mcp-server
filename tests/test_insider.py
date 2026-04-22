"""
Tests for insider/congressional/Form 13F tools
"""
import pytest
from unittest.mock import patch


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_latest_insider_trading(mock_request):
    mock_request.return_value = [{
        "transactionDate": "2026-04-10",
        "symbol": "AAPL",
        "reportingName": "John Doe",
        "acquisitionOrDisposition": "A",
        "price": 180.5,
        "securitiesTransacted": 1000
    }]
    from src.tools.insider import get_latest_insider_trading
    result = await get_latest_insider_trading(page=0, limit=100)
    mock_request.assert_called_once_with("insider-trading/latest", {"page": 0, "limit": 100})
    assert "# Latest Insider Trading" in result
    assert "AAPL" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_senate_trades(mock_request):
    mock_request.return_value = [{"date": "2026-04-01", "symbol": "AAPL", "name": "Jane Senator", "type": "Purchase", "price": 181, "amount": "$1,001 - $15,000"}]
    from src.tools.insider import get_senate_trades
    result = await get_senate_trades("AAPL", limit=10)
    mock_request.assert_called_once_with("senate-trades", {"symbol": "AAPL", "limit": 10})
    assert "# Senate Trades for AAPL" in result
    assert "Jane Senator" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_latest_institutional_ownership_filings(mock_request):
    mock_request.return_value = [{"filingDate": "2026-04-01", "cik": "0001067983", "formType": "13F-HR", "link": "https://example.com"}]
    from src.tools.insider import get_latest_institutional_ownership_filings
    result = await get_latest_institutional_ownership_filings(page=0, limit=25)
    mock_request.assert_called_once_with("institutional-ownership/latest", {"page": 0, "limit": 25})
    assert "# Institutional Ownership Filings (Latest)" in result
    assert "13F-HR" in result


@pytest.mark.asyncio
async def test_get_institutional_ownership_extract_invalid_quarter():
    from src.tools.insider import get_institutional_ownership_extract
    result = await get_institutional_ownership_extract(cik="0001067983", year=2025, quarter=5)
    assert "Error: quarter must be one of 1, 2, 3, 4" in result
