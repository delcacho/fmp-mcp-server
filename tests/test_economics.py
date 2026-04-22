"""
Tests for economics-related tools
"""
import pytest
from unittest.mock import patch


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_treasury_rates(mock_request):
    mock_request.return_value = [{"date": "2026-04-20", "month1": 5.3, "month3": 5.2, "month6": 5.1, "year1": 4.9, "year2": 4.5, "year5": 4.2, "year10": 4.1, "year30": 4.3}]
    from src.tools.economics import get_treasury_rates
    result = await get_treasury_rates(limit=10)
    mock_request.assert_called_once_with("treasury-rates", {"limit": 10})
    assert "# U.S. Treasury Rates" in result
    assert "2026-04-20" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_economic_indicators(mock_request):
    mock_request.return_value = [{"date": "2026-01-01", "name": "GDP", "value": 2.8}]
    from src.tools.economics import get_economic_indicators
    result = await get_economic_indicators("GDP", limit=100)
    mock_request.assert_called_once_with("economic-indicators", {"name": "GDP", "limit": 100})
    assert "# Economic Indicator: GDP" in result
    assert "2.8" in result


@pytest.mark.asyncio
async def test_get_market_risk_premium_invalid_limit():
    from src.tools.economics import get_market_risk_premium
    result = await get_market_risk_premium(limit=0)
    assert "Error: limit must be between 1 and 5000" in result
