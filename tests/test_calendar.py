"""
Tests for calendar-related tools
"""
import pytest
from unittest.mock import patch


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_company_dividends_tool(mock_request, mock_company_dividends_response):
    """Test company dividends tool with mock data"""
    # Set up the mock
    mock_request.return_value = mock_company_dividends_response
    
    # Import after patching
    from src.tools.calendar import get_company_dividends
    
    # Execute the tool
    result = await get_company_dividends(symbol="AAPL", limit=10)
    
    # Verify API was called with correct parameters
    mock_request.assert_called_once_with("dividends", {"symbol": "AAPL", "limit": 10})
    
    # Assertions about the result
    assert isinstance(result, str)
    assert "# Dividend History for AAPL" in result
    assert "## Dividend History" in result
    assert "| Date | Dividend | Adjusted Dividend | Record Date | Payment Date | Declaration Date |" in result
    assert "**Dividend Frequency**: Quarterly" in result
    assert "**Current Yield**: 0.43%" in result
    assert "**Latest Dividend**: $0.2500" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_company_dividends_tool_invalid_limit(mock_request):
    """Test company dividends tool with invalid limit"""
    # Import after patching (no need to mock response for parameter validation)
    from src.tools.calendar import get_company_dividends
    
    # Execute the tool with invalid limit
    result = await get_company_dividends(symbol="AAPL", limit=0)
    
    # Assertions
    assert "Error: limit must be between 1 and 1000" in result
    assert not mock_request.called  # API should not be called


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_company_dividends_tool_error(mock_request):
    """Test company dividends tool error handling"""
    # Set up the mock with an error
    mock_request.return_value = {"error": "API error", "message": "Failed to fetch data"}
    
    # Import after patching
    from src.tools.calendar import get_company_dividends
    
    # Execute the tool
    result = await get_company_dividends(symbol="INVALID")
    
    # Assertions
    assert "Error fetching dividend data for INVALID" in result
    assert "Failed to fetch data" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_company_dividends_tool_empty_response(mock_request):
    """Test company dividends tool with empty response"""
    # Set up the mock with empty array
    mock_request.return_value = []
    
    # Import after patching
    from src.tools.calendar import get_company_dividends
    
    # Execute the tool
    result = await get_company_dividends(symbol="NONEXISTENT")
    
    # Assertions
    assert "No dividend data found for symbol NONEXISTENT" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_dividends_calendar_tool(mock_request, mock_dividends_calendar_response):
    """Test dividends calendar tool with mock data"""
    # Set up the mock
    mock_request.return_value = mock_dividends_calendar_response
    
    # Import after patching
    from src.tools.calendar import get_dividends_calendar
    
    # Execute the tool with specific dates
    result = await get_dividends_calendar(from_date="2025-02-01", to_date="2025-02-28", limit=50)
    
    # Verify API was called with correct parameters
    mock_request.assert_called_once_with("dividends-calendar", 
                                         {"from": "2025-02-01", "to": "2025-02-28", "limit": 50})
    
    # Assertions about the result
    assert isinstance(result, str)
    assert "# Dividend Calendar: 2025-02-01 to 2025-02-28" in result
    assert "## 2025-02-04" in result  # First date entry
    assert "1D0.SI" in result         # First symbol
    assert "| Symbol | Dividend | Yield | Frequency | Record Date | Payment Date | Declaration Date |" in result
    assert "6.25%" in result          # Yield value
    assert "Semi-Annual" in result    # Frequency
    assert "## 2025-02-07" in result  # Another date entry
    assert "AAPL" in result           # Apple symbol
    assert "## 2025-02-14" in result  # Another date entry 
    assert "MSFT" in result           # Microsoft symbol


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_dividends_calendar_tool_default_dates(mock_request, mock_dividends_calendar_response):
    """Test dividends calendar tool with default dates"""
    # Set up the mock
    mock_request.return_value = mock_dividends_calendar_response
    
    # Import after patching
    from src.tools.calendar import get_dividends_calendar
    
    # Execute the tool with default dates
    result = await get_dividends_calendar(limit=50)
    
    # Verify API was called (don't check exact date parameters as they depend on current date)
    assert mock_request.called
    
    # Get the API call arguments
    endpoint, params = mock_request.call_args[0][0], mock_request.call_args[0][1]
    assert endpoint == "dividends-calendar"
    assert "from" in params
    assert "to" in params
    assert params["limit"] == 50
    
    # Assertions about the result format
    assert isinstance(result, str)
    assert "# Dividend Calendar:" in result
    assert "| Symbol | Dividend | Yield | Frequency | Record Date | Payment Date | Declaration Date |" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_dividends_calendar_tool_invalid_limit(mock_request):
    """Test dividends calendar tool with invalid limit"""
    # Import after patching (no need to mock response for parameter validation)
    from src.tools.calendar import get_dividends_calendar
    
    # Execute the tool with invalid limit
    result = await get_dividends_calendar(limit=0)
    
    # Assertions
    assert "Error: limit must be between 1 and 3000" in result
    assert not mock_request.called  # API should not be called


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_dividends_calendar_tool_invalid_date_format(mock_request):
    """Test dividends calendar tool with invalid date format"""
    # Import after patching (no need to mock response for parameter validation)
    from src.tools.calendar import get_dividends_calendar
    
    # Execute the tool with invalid date format
    result = await get_dividends_calendar(from_date="01-08-2023", to_date="2023-08-31")
    
    # Assertions
    assert "Error: dates must be in YYYY-MM-DD format" in result
    assert not mock_request.called  # API should not be called


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_dividends_calendar_tool_invalid_date_range(mock_request):
    """Test dividends calendar tool with invalid date range"""
    # Import after patching (no need to mock response for parameter validation)
    from src.tools.calendar import get_dividends_calendar
    
    # Execute the tool with to_date before from_date
    result = await get_dividends_calendar(from_date="2023-08-31", to_date="2023-08-01")
    
    # Assertions
    assert "Error: 'to_date' must be after 'from_date'" in result
    assert not mock_request.called  # API should not be called
    
    # Execute the tool with date range > 90 days
    result = await get_dividends_calendar(from_date="2023-01-01", to_date="2023-05-01")
    
    # Assertions
    assert "Error: Maximum date range is 90 days" in result
    assert not mock_request.called  # API should not be called


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_dividends_calendar_tool_error(mock_request):
    """Test dividends calendar tool error handling"""
    # Set up the mock with an error
    mock_request.return_value = {"error": "API error", "message": "Failed to fetch data"}
    
    # Import after patching
    from src.tools.calendar import get_dividends_calendar
    
    # Execute the tool
    result = await get_dividends_calendar()
    
    # Assertions
    assert "Error fetching dividends calendar" in result
    assert "Failed to fetch data" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_dividends_calendar_tool_empty_response(mock_request):
    """Test dividends calendar tool with empty response"""
    # Set up the mock with empty array
    mock_request.return_value = []
    
    # Import after patching
    from src.tools.calendar import get_dividends_calendar
    
    # Execute the tool
    result = await get_dividends_calendar(from_date="2023-08-01", to_date="2023-08-31")
    
    # Assertions
    assert "No dividend events found between 2023-08-01 and 2023-08-31" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_earnings_calendar_tool(mock_request):
    mock_request.return_value = [
        {
            "date": "2026-05-01",
            "symbol": "AAPL",
            "epsEstimated": 1.5,
            "eps": 1.6,
            "revenueEstimated": 90000000000,
            "revenue": 92000000000
        }
    ]
    from src.tools.calendar import get_earnings_calendar
    result = await get_earnings_calendar(limit=50)
    mock_request.assert_called_once_with("earnings-calendar", {"limit": 50})
    assert "# Earnings Calendar" in result
    assert "AAPL" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_ipos_calendar_tool(mock_request):
    mock_request.return_value = [
        {
            "date": "2026-06-10",
            "symbol": "TEST",
            "companyName": "Test Corp",
            "exchange": "NASDAQ",
            "numberOfShares": 1000000,
            "priceRange": "$10-$12"
        }
    ]
    from src.tools.calendar import get_ipos_calendar
    result = await get_ipos_calendar(limit=25)
    mock_request.assert_called_once_with("ipos-calendar", {"limit": 25})
    assert "# IPOs Calendar" in result
    assert "Test Corp" in result


@pytest.mark.asyncio
@patch('src.api.client.fmp_api_request')
async def test_get_splits_calendar_tool(mock_request):
    mock_request.return_value = [
        {
            "date": "2026-07-15",
            "symbol": "GBK.ST",
            "companyName": "Globek AB",
            "numerator": 1,
            "denominator": 100
        }
    ]
    from src.tools.calendar import get_splits_calendar
    result = await get_splits_calendar(limit=25)
    mock_request.assert_called_once_with("splits-calendar", {"limit": 25})
    assert "# Stock Splits Calendar" in result
    assert "1:100" in result
