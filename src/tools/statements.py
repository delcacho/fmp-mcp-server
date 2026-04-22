"""
Financial statement-related tools for the FMP MCP server

This module contains tools related to the Financial Statements section of the Financial Modeling Prep API
"""
from typing import Dict, Any, Optional, List, Union

from src.api.client import fmp_api_request

# Helper function for formatting numbers with commas
def format_number(value: Any) -> str:
    """Format a number with commas, or return as-is if not a number"""
    if isinstance(value, (int, float)):
        return f"{value:,}"
    return str(value)


async def get_income_statement(symbol: str, period: str = "annual", limit: int = 1) -> str:
    """
    Get income statement for a company
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, MSFT, TSLA)
        period: Data period - "annual" or "quarter"
        limit: Number of periods to return (1-120)
        
    Returns:
        Income statement data
    """
    # Validate inputs
    if period not in ["annual", "quarter"]:
        return "Error: period must be 'annual' or 'quarter'"
    
    if not 1 <= limit <= 120:
        return "Error: limit must be between 1 and 120"
    
    endpoint = "income-statement"
    params = {"symbol": symbol, "period": period, "limit": limit}
    
    # Call API
    data = await fmp_api_request(endpoint, params)
    
    if isinstance(data, dict) and "error" in data:
        return f"Error fetching income statement for {symbol}: {data.get('message', 'Unknown error')}"
    
    if not data or not isinstance(data, list) or len(data) == 0:
        return f"No income statement data found for symbol {symbol}"
    
    # Format the response
    result = [f"# Income Statement for {symbol}"]
    
    for statement in data:
        # Header information
        result.append(f"\n## Period: {statement.get('date', 'Unknown')}")
        result.append(f"**Report Type**: {statement.get('period', 'Unknown').capitalize()}")
        result.append(f"**Currency**: {statement.get('reportedCurrency', 'USD')}")
        result.append(f"**Fiscal Year**: {statement.get('fiscalYear', 'N/A')}")
        result.append(f"**Filing Date**: {statement.get('filingDate', 'N/A')}")
        result.append(f"**Accepted Date**: {statement.get('acceptedDate', 'N/A')}")
        result.append(f"**CIK**: {statement.get('cik', 'N/A')}")
        result.append("")
        
        # Revenue section
        result.append("### Revenue Metrics")
        result.append(f"**Revenue**: ${format_number(statement.get('revenue', 'N/A'))}")
        result.append(f"**Cost of Revenue**: ${format_number(statement.get('costOfRevenue', 'N/A'))}")
        result.append(f"**Gross Profit**: ${format_number(statement.get('grossProfit', 'N/A'))}")
        result.append("")
        
        # Expense section
        result.append("### Expense Breakdown")
        result.append(f"**Research and Development**: ${format_number(statement.get('researchAndDevelopmentExpenses', 'N/A'))}")
        result.append(f"**Selling, General, and Administrative**: ${format_number(statement.get('sellingGeneralAndAdministrativeExpenses', 'N/A'))}")
        result.append(f"**General and Administrative**: ${format_number(statement.get('generalAndAdministrativeExpenses', 'N/A'))}")
        result.append(f"**Selling and Marketing**: ${format_number(statement.get('sellingAndMarketingExpenses', 'N/A'))}")
        result.append(f"**Other Expenses**: ${format_number(statement.get('otherExpenses', 'N/A'))}")
        result.append(f"**Operating Expenses**: ${format_number(statement.get('operatingExpenses', 'N/A'))}")
        result.append(f"**Cost and Expenses**: ${format_number(statement.get('costAndExpenses', 'N/A'))}")
        result.append(f"**Depreciation and Amortization**: ${format_number(statement.get('depreciationAndAmortization', 'N/A'))}")
        result.append("")
        
        # Income and profitability
        result.append("### Income and Profitability")
        result.append(f"**Net Interest Income**: ${format_number(statement.get('netInterestIncome', 'N/A'))}")
        result.append(f"**Interest Income**: ${format_number(statement.get('interestIncome', 'N/A'))}")
        result.append(f"**Interest Expense**: ${format_number(statement.get('interestExpense', 'N/A'))}")
        result.append(f"**Non-Operating Income**: ${format_number(statement.get('nonOperatingIncomeExcludingInterest', 'N/A'))}")
        result.append(f"**Other Income/Expenses Net**: ${format_number(statement.get('totalOtherIncomeExpensesNet', 'N/A'))}")
        result.append("")
        
        # Operating metrics
        result.append("### Operating Metrics")
        result.append(f"**Operating Income**: ${format_number(statement.get('operatingIncome', 'N/A'))}")
        result.append(f"**EBITDA**: ${format_number(statement.get('ebitda', 'N/A'))}")
        result.append(f"**EBIT**: ${format_number(statement.get('ebit', 'N/A'))}")
        result.append("")
        
        # Tax and net income
        result.append("### Tax and Net Income")
        result.append(f"**Income Before Tax**: ${format_number(statement.get('incomeBeforeTax', 'N/A'))}")
        result.append(f"**Income Tax Expense**: ${format_number(statement.get('incomeTaxExpense', 'N/A'))}")
        result.append(f"**Net Income from Continuing Operations**: ${format_number(statement.get('netIncomeFromContinuingOperations', 'N/A'))}")
        result.append(f"**Net Income from Discontinued Operations**: ${format_number(statement.get('netIncomeFromDiscontinuedOperations', 'N/A'))}")
        result.append(f"**Other Adjustments to Net Income**: ${format_number(statement.get('otherAdjustmentsToNetIncome', 'N/A'))}")
        result.append(f"**Net Income Deductions**: ${format_number(statement.get('netIncomeDeductions', 'N/A'))}")
        result.append(f"**Net Income**: ${format_number(statement.get('netIncome', 'N/A'))}")
        result.append(f"**Bottom Line Net Income**: ${format_number(statement.get('bottomLineNetIncome', 'N/A'))}")
        result.append("")
        
        # Per share data
        result.append("### Per Share Data")
        result.append(f"**EPS**: ${format_number(statement.get('eps', 'N/A'))}")
        result.append(f"**EPS Diluted**: ${format_number(statement.get('epsDiluted', 'N/A'))}")
        result.append(f"**Weighted Average Shares Outstanding**: {format_number(statement.get('weightedAverageShsOut', 'N/A'))}")
        result.append(f"**Weighted Average Shares Outstanding (Diluted)**: {format_number(statement.get('weightedAverageShsOutDil', 'N/A'))}")
    
    return "\n".join(result)


async def get_balance_sheet_statement(symbol: str, period: str = "annual", limit: int = 1) -> str:
    """
    Get balance sheet statement for a company

    Args:
        symbol: Stock ticker symbol (e.g., AAPL, MSFT, TSLA)
        period: Data period - "annual" or "quarter"
        limit: Number of periods to return (1-120)

    Returns:
        Balance sheet statement data
    """
    if period not in ["annual", "quarter"]:
        return "Error: period must be 'annual' or 'quarter'"

    if not 1 <= limit <= 120:
        return "Error: limit must be between 1 and 120"

    endpoint = "balance-sheet-statement"
    params = {"symbol": symbol, "period": period, "limit": limit}

    data = await fmp_api_request(endpoint, params)

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching balance sheet statement for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list) or len(data) == 0:
        return f"No balance sheet statement data found for symbol {symbol}"

    result = [f"# Balance Sheet Statement for {symbol}"]

    for statement in data:
        result.append(f"\n## Period: {statement.get('date', 'Unknown')}")
        result.append(f"**Report Type**: {statement.get('period', 'Unknown').capitalize()}")
        result.append(f"**Currency**: {statement.get('reportedCurrency', 'USD')}")
        result.append(f"**Fiscal Year**: {statement.get('fiscalYear', 'N/A')}")
        result.append(f"**Filing Date**: {statement.get('filingDate', 'N/A')}")
        result.append(f"**Accepted Date**: {statement.get('acceptedDate', 'N/A')}")
        result.append(f"**CIK**: {statement.get('cik', 'N/A')}")
        result.append("")

        result.append("### Assets")
        result.append(f"**Cash and Cash Equivalents**: ${format_number(statement.get('cashAndCashEquivalents', 'N/A'))}")
        result.append(f"**Short Term Investments**: ${format_number(statement.get('shortTermInvestments', 'N/A'))}")
        result.append(f"**Cash and Short Term Investments**: ${format_number(statement.get('cashAndShortTermInvestments', 'N/A'))}")
        result.append(f"**Net Receivables**: ${format_number(statement.get('netReceivables', 'N/A'))}")
        result.append(f"**Inventory**: ${format_number(statement.get('inventory', 'N/A'))}")
        result.append(f"**Total Current Assets**: ${format_number(statement.get('totalCurrentAssets', 'N/A'))}")
        result.append(f"**Property, Plant & Equipment (Net)**: ${format_number(statement.get('propertyPlantEquipmentNet', 'N/A'))}")
        result.append(f"**Goodwill**: ${format_number(statement.get('goodwill', 'N/A'))}")
        result.append(f"**Intangible Assets**: ${format_number(statement.get('intangibleAssets', 'N/A'))}")
        result.append(f"**Total Non-Current Assets**: ${format_number(statement.get('totalNonCurrentAssets', 'N/A'))}")
        result.append(f"**Total Assets**: ${format_number(statement.get('totalAssets', 'N/A'))}")
        result.append("")

        result.append("### Liabilities")
        result.append(f"**Accounts Payables**: ${format_number(statement.get('accountPayables', 'N/A'))}")
        result.append(f"**Short Term Debt**: ${format_number(statement.get('shortTermDebt', 'N/A'))}")
        result.append(f"**Total Current Liabilities**: ${format_number(statement.get('totalCurrentLiabilities', 'N/A'))}")
        result.append(f"**Long Term Debt**: ${format_number(statement.get('longTermDebt', 'N/A'))}")
        result.append(f"**Total Non-Current Liabilities**: ${format_number(statement.get('totalNonCurrentLiabilities', 'N/A'))}")
        result.append(f"**Total Liabilities**: ${format_number(statement.get('totalLiabilities', 'N/A'))}")
        result.append("")

        result.append("### Shareholders' Equity")
        result.append(f"**Retained Earnings**: ${format_number(statement.get('retainedEarnings', 'N/A'))}")
        result.append(f"**Total Stockholders Equity**: ${format_number(statement.get('totalStockholdersEquity', 'N/A'))}")
        result.append(f"**Total Debt**: ${format_number(statement.get('totalDebt', 'N/A'))}")
        result.append(f"**Net Debt**: ${format_number(statement.get('netDebt', 'N/A'))}")

    return "\n".join(result)


async def get_cash_flow_statement(symbol: str, period: str = "annual", limit: int = 1) -> str:
    """
    Get cash flow statement for a company

    Args:
        symbol: Stock ticker symbol (e.g., AAPL, MSFT, TSLA)
        period: Data period - "annual" or "quarter"
        limit: Number of periods to return (1-120)

    Returns:
        Cash flow statement data
    """
    if period not in ["annual", "quarter"]:
        return "Error: period must be 'annual' or 'quarter'"

    if not 1 <= limit <= 120:
        return "Error: limit must be between 1 and 120"

    endpoint = "cash-flow-statement"
    params = {"symbol": symbol, "period": period, "limit": limit}

    data = await fmp_api_request(endpoint, params)

    if isinstance(data, dict) and "error" in data:
        return f"Error fetching cash flow statement for {symbol}: {data.get('message', 'Unknown error')}"

    if not data or not isinstance(data, list) or len(data) == 0:
        return f"No cash flow statement data found for symbol {symbol}"

    result = [f"# Cash Flow Statement for {symbol}"]

    for statement in data:
        result.append(f"\n## Period: {statement.get('date', 'Unknown')}")
        result.append(f"**Report Type**: {statement.get('period', 'Unknown').capitalize()}")
        result.append(f"**Currency**: {statement.get('reportedCurrency', 'USD')}")
        result.append(f"**Fiscal Year**: {statement.get('fiscalYear', 'N/A')}")
        result.append(f"**Filing Date**: {statement.get('filingDate', 'N/A')}")
        result.append(f"**Accepted Date**: {statement.get('acceptedDate', 'N/A')}")
        result.append(f"**CIK**: {statement.get('cik', 'N/A')}")
        result.append("")

        result.append("### Operating Activities")
        result.append(f"**Net Income**: ${format_number(statement.get('netIncome', 'N/A'))}")
        result.append(f"**Depreciation & Amortization**: ${format_number(statement.get('depreciationAndAmortization', 'N/A'))}")
        result.append(f"**Deferred Income Tax**: ${format_number(statement.get('deferredIncomeTax', 'N/A'))}")
        result.append(f"**Stock Based Compensation**: ${format_number(statement.get('stockBasedCompensation', 'N/A'))}")
        result.append(f"**Change in Working Capital**: ${format_number(statement.get('changeInWorkingCapital', 'N/A'))}")
        result.append(f"**Net Cash Provided by Operating Activities**: ${format_number(statement.get('netCashProvidedByOperatingActivities', 'N/A'))}")
        result.append("")

        result.append("### Investing Activities")
        result.append(f"**Investments in Property, Plant & Equipment**: ${format_number(statement.get('investmentsInPropertyPlantAndEquipment', 'N/A'))}")
        result.append(f"**Acquisitions Net**: ${format_number(statement.get('acquisitionsNet', 'N/A'))}")
        result.append(f"**Purchases of Investments**: ${format_number(statement.get('purchasesOfInvestments', 'N/A'))}")
        result.append(f"**Sales/Maturities of Investments**: ${format_number(statement.get('salesMaturitiesOfInvestments', 'N/A'))}")
        result.append(f"**Net Cash Used for Investing Activities**: ${format_number(statement.get('netCashUsedForInvestingActivites', 'N/A'))}")
        result.append("")

        result.append("### Financing Activities")
        result.append(f"**Debt Repayment**: ${format_number(statement.get('debtRepayment', 'N/A'))}")
        result.append(f"**Common Stock Issued**: ${format_number(statement.get('commonStockIssued', 'N/A'))}")
        result.append(f"**Common Stock Repurchased**: ${format_number(statement.get('commonStockRepurchased', 'N/A'))}")
        result.append(f"**Dividends Paid**: ${format_number(statement.get('dividendsPaid', 'N/A'))}")
        result.append(f"**Net Cash Used/Provided by Financing Activities**: ${format_number(statement.get('netCashUsedProvidedByFinancingActivities', 'N/A'))}")
        result.append("")

        result.append("### Cash Flow Summary")
        result.append(f"**Operating Cash Flow**: ${format_number(statement.get('operatingCashFlow', 'N/A'))}")
        result.append(f"**Capital Expenditure**: ${format_number(statement.get('capitalExpenditure', 'N/A'))}")
        result.append(f"**Free Cash Flow**: ${format_number(statement.get('freeCashFlow', 'N/A'))}")
        result.append(f"**Net Change in Cash**: ${format_number(statement.get('netChangeInCash', 'N/A'))}")
        result.append(f"**Cash at End of Period**: ${format_number(statement.get('cashAtEndOfPeriod', 'N/A'))}")
        result.append(f"**Cash at Beginning of Period**: ${format_number(statement.get('cashAtBeginningOfPeriod', 'N/A'))}")

    return "\n".join(result)
