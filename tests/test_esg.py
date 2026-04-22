"""
Tests for ESG-related tools
"""
import pytest
from unittest.mock import patch


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_esg_ratings(mock_request):
    mock_request.return_value = [{"date": "2025-12-31", "esgScore": 72.5, "environmentalScore": 68, "socialScore": 75, "governanceScore": 74, "controversyScore": 10}]
    from src.tools.esg import get_esg_ratings
    result = await get_esg_ratings("AAPL")
    mock_request.assert_called_once_with("esg-ratings", {"symbol": "AAPL"})
    assert "# ESG Ratings for AAPL" in result
    assert "72.5" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_esg_benchmark(mock_request):
    mock_request.return_value = [{"symbol": "AAPL", "companyName": "Apple Inc.", "esgScore": 72.5, "industry": "Consumer Electronics"}]
    from src.tools.esg import get_esg_benchmark
    result = await get_esg_benchmark(limit=50)
    mock_request.assert_called_once_with("esg-benchmark", {"limit": 50})
    assert "# ESG Benchmark Comparison" in result
    assert "Apple Inc." in result


@pytest.mark.asyncio
async def test_get_esg_benchmark_invalid_limit():
    from src.tools.esg import get_esg_benchmark
    result = await get_esg_benchmark(limit=0)
    assert "Error: limit must be between 1 and 5000" in result
