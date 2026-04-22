"""
Tests for fundamentals-related tools
"""
import pytest
from unittest.mock import patch


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_financial_ratios(mock_request):
    mock_request.return_value = [{"date": "2024-12-31", "currentRatio": 1.2, "grossProfitMargin": 0.45}]
    from src.tools.fundamentals import get_financial_ratios
    result = await get_financial_ratios("AAPL", period="annual", limit=5)
    mock_request.assert_called_once_with("ratios", {"symbol": "AAPL", "period": "annual", "limit": 5})
    assert "# Financial Ratios for AAPL (annual)" in result
    assert "Current Ratio" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_key_metrics_ttm(mock_request):
    mock_request.return_value = [{"date": "2024-12-31", "peRatioTTM": 30.1, "freeCashFlowPerShareTTM": 6.2}]
    from src.tools.fundamentals import get_key_metrics_ttm
    result = await get_key_metrics_ttm("MSFT")
    mock_request.assert_called_once_with("key-metrics-ttm", {"symbol": "MSFT"})
    assert "# Key Metrics TTM for MSFT" in result
    assert "Per Share" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_latest_financial_statements(mock_request):
    mock_request.return_value = [{"symbol": "AAPL", "date": "2024-12-31", "period": "Q4", "fiscalYear": "2024", "filingDate": "2025-02-01"}]
    from src.tools.fundamentals import get_latest_financial_statements
    result = await get_latest_financial_statements(page=0, limit=50)
    mock_request.assert_called_once_with("latest-financial-statements", {"page": 0, "limit": 50})
    assert "# Latest Financial Statements" in result
    assert "AAPL" in result


@pytest.mark.asyncio
async def test_get_financial_ratios_invalid_period():
    from src.tools.fundamentals import get_financial_ratios
    result = await get_financial_ratios("AAPL", period="monthly")
    assert "Error: period must be 'annual' or 'quarter'" in result
