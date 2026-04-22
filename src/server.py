"""
Financial Modeling Prep MCP Server

This server provides tools, resources, and prompts for interacting with
the Financial Modeling Prep API via the Model Context Protocol.
"""
import os
import pathlib
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = pathlib.Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
from mcp.server.fastmcp import FastMCP, Context

# Import tools
from src.tools.company import (
    get_company_profile,
    get_company_notes,
    get_company_news,
    get_company_earnings_transcript,
    get_company_transcript_dates,
    get_company_sec_filings,
    get_sec_form_text,
)
from src.tools.statements import (
    get_income_statement,
    get_balance_sheet_statement,
    get_cash_flow_statement,
)
from src.tools.search import search_by_symbol, search_by_name
from src.tools.quote import get_quote, get_quote_change, get_aftermarket_quote
from src.tools.charts import get_price_change
from src.tools.analyst import get_ratings_snapshot, get_financial_estimates, get_price_target_news, get_price_target_latest_news
from src.tools.calendar import (
    get_company_dividends,
    get_dividends_calendar,
    get_earnings_calendar,
    get_ipos_calendar,
    get_splits_calendar,
)
from src.tools.indices import get_index_list, get_index_quote
from src.tools.market_performers import get_biggest_gainers, get_biggest_losers, get_most_active
from src.tools.market_hours import get_market_hours
from src.tools.etf import get_etf_sectors, get_etf_countries, get_etf_holdings
from src.tools.commodities import get_commodities_list, get_commodities_prices, get_historical_price_eod_light
from src.tools.crypto import get_crypto_list, get_crypto_quote
from src.tools.forex import get_forex_list, get_forex_quotes
from src.tools.technical_indicators import get_ema
from src.tools.universe import get_ticker_universe, get_available_exchanges, get_available_countries, get_available_sectors, get_available_industries
from src.tools.fundamentals import (
    get_financial_ratios,
    get_financial_ratios_ttm,
    get_key_metrics,
    get_key_metrics_ttm,
    get_financial_growth,
    get_latest_financial_statements,
    get_enterprise_values,
    get_as_reported_financial_statements,
)
from src.tools.economics import (
    get_treasury_rates,
    get_economic_indicators,
    get_economic_calendar,
    get_market_risk_premium,
)
from src.tools.insider import (
    get_latest_insider_trading,
    search_insider_trading,
    search_insider_trading_by_reporting_name,
    get_latest_senate_disclosures,
    get_latest_house_disclosures,
    get_senate_trades,
    get_house_trades,
    get_senate_trades_by_name,
    get_house_trades_by_name,
    get_latest_institutional_ownership_filings,
    get_institutional_ownership_extract,
)
from src.tools.esg import get_esg_disclosures, get_esg_ratings, get_esg_benchmark

# Import resources
from src.resources.company import get_stock_info_resource, get_financial_statement_resource, get_stock_peers_resource, get_price_targets_resource
from src.resources.market import get_market_snapshot_resource

# Import prompts
from src.prompts.templates import (
    company_analysis, financial_statement_analysis, stock_comparison,
    market_outlook, investment_idea_generation, technical_analysis,
    economic_indicator_analysis
)

from mcp.server.transport_security import TransportSecuritySettings
transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=False,
    allowed_hosts=[
        "raspidomo.local:*",
        "127.0.0.1:*",
        "localhost:*",
        "[::1]:*",
        "*"
    ],
    allowed_origins=[
        "http://raspidomo.local:*",
        "http://127.0.0.1:*",
        "http://localhost:*",
        "http://[::1]:*",
    ],
)


# Run the server if executed directly
if __name__ == "__main__":
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description="Run the FMP MCP Server")
    parser.add_argument("--sse", action="store_true", help="Run as an SSE server")
    parser.add_argument("--streamable-http", action="store_true", help="Run as a Streamable HTTP server")
    parser.add_argument("--stateless", action="store_true", help="Run in stateless mode (for Streamable HTTP)")
    parser.add_argument("--json-response", action="store_true", help="Use JSON responses instead of SSE streams")
    default_port = int(os.environ.get("PORT", 8000))
    parser.add_argument("--port", type=int, default=default_port, help=f"Port for server (default: {default_port})")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host for server (default: 0.0.0.0)")
    
    args = parser.parse_args()
    
    # Check for conflicting transport options
    if args.sse and args.streamable_http:
        print("Error: Cannot specify both --sse and --streamable-http")
        sys.exit(1)
    
    # Create the MCP server
    mcp = FastMCP(
        "FMP Financial Data",
        dependencies=["httpx"],
        stateless_http=args.streamable_http,
        json_response=args.json_response,
        transport_security=transport_security,
       # host=args.host
    )

    # Register tools
    mcp.tool()(get_company_profile)
    mcp.tool()(get_company_notes)
    mcp.tool()(get_company_news)
    mcp.tool()(get_company_earnings_transcript)
    mcp.tool()(get_company_transcript_dates)
    mcp.tool()(get_company_sec_filings)
    mcp.tool()(get_sec_form_text)
    mcp.tool()(get_quote)
    mcp.tool()(get_quote_change)
    mcp.tool()(get_aftermarket_quote)
    mcp.tool()(get_price_change)
    mcp.tool()(get_income_statement)
    mcp.tool()(get_balance_sheet_statement)
    mcp.tool()(get_cash_flow_statement)
    mcp.tool()(search_by_symbol)
    mcp.tool()(search_by_name)
    mcp.tool()(get_ratings_snapshot)
    mcp.tool()(get_financial_estimates)
    mcp.tool()(get_price_target_news)
    mcp.tool()(get_price_target_latest_news)
    mcp.tool()(get_company_dividends)
    mcp.tool()(get_dividends_calendar)
    mcp.tool()(get_earnings_calendar)
    mcp.tool()(get_ipos_calendar)
    mcp.tool()(get_splits_calendar)
    mcp.tool()(get_index_list)
    mcp.tool()(get_index_quote)
    mcp.tool()(get_biggest_gainers)
    mcp.tool()(get_biggest_losers)
    mcp.tool()(get_most_active)
    mcp.tool()(get_market_hours)
    mcp.tool()(get_etf_sectors)
    mcp.tool()(get_etf_countries)
    mcp.tool()(get_etf_holdings)
    mcp.tool()(get_commodities_list)
    mcp.tool()(get_commodities_prices)
    mcp.tool()(get_historical_price_eod_light)
    mcp.tool()(get_crypto_list)
    mcp.tool()(get_crypto_quote)
    mcp.tool()(get_forex_list)
    mcp.tool()(get_forex_quotes)
    mcp.tool()(get_ema)
    mcp.tool()(get_ticker_universe)
    mcp.tool()(get_available_exchanges)
    mcp.tool()(get_available_countries)
    mcp.tool()(get_available_sectors)
    mcp.tool()(get_available_industries)
    mcp.tool()(get_financial_ratios)
    mcp.tool()(get_financial_ratios_ttm)
    mcp.tool()(get_key_metrics)
    mcp.tool()(get_key_metrics_ttm)
    mcp.tool()(get_financial_growth)
    mcp.tool()(get_latest_financial_statements)
    mcp.tool()(get_enterprise_values)
    mcp.tool()(get_as_reported_financial_statements)
    mcp.tool()(get_treasury_rates)
    mcp.tool()(get_economic_indicators)
    mcp.tool()(get_economic_calendar)
    mcp.tool()(get_market_risk_premium)
    mcp.tool()(get_latest_insider_trading)
    mcp.tool()(search_insider_trading)
    mcp.tool()(search_insider_trading_by_reporting_name)
    mcp.tool()(get_latest_senate_disclosures)
    mcp.tool()(get_latest_house_disclosures)
    mcp.tool()(get_senate_trades)
    mcp.tool()(get_house_trades)
    mcp.tool()(get_senate_trades_by_name)
    mcp.tool()(get_house_trades_by_name)
    mcp.tool()(get_latest_institutional_ownership_filings)
    mcp.tool()(get_institutional_ownership_extract)
    mcp.tool()(get_esg_disclosures)
    mcp.tool()(get_esg_ratings)
    mcp.tool()(get_esg_benchmark)

    # Register resources
    mcp.resource("stock-info://{symbol}")(get_stock_info_resource)
    mcp.resource("market-snapshot://current")(get_market_snapshot_resource)
    mcp.resource("stock-peers://{symbol}")(get_stock_peers_resource)
    mcp.resource("price-targets://{symbol}")(get_price_targets_resource)

    # Register prompts
    mcp.prompt()(company_analysis)
    mcp.prompt()(financial_statement_analysis)
    mcp.prompt()(stock_comparison)
    mcp.prompt()(market_outlook)
    mcp.prompt()(investment_idea_generation)
    mcp.prompt()(technical_analysis)
    mcp.prompt()(economic_indicator_analysis)
    if args.sse:
        import uvicorn
        from starlette.applications import Starlette
        from starlette.routing import Mount, Route
        from starlette.responses import JSONResponse
        
        # Health check endpoint
        async def health_check(request):
            _ = request  # Suppress unused parameter warning
            return JSONResponse({"status": "healthy", "service": "fmp-mcp-server"})
        
        # Create Starlette app with health check and MCP server mounted as SSE app
        app = Starlette(
            routes=[
                Route("/health", health_check, methods=["GET"]),
                Mount("/", app=mcp.sse_app()),
            ]
        )
        
        # Print information message
        print(f"Starting FMP MCP Server (SSE mode) on http://{args.host}:{args.port}")
        print(f"API Key configured: {'Yes' if os.environ.get('FMP_API_KEY') else 'No - using demo mode'}")
        
        # Run the server
        uvicorn.run(app, host=args.host, port=args.port)
    elif args.streamable_http:
        import uvicorn
        from starlette.applications import Starlette
        from starlette.routing import Mount, Route
        from starlette.responses import JSONResponse
        
        # Determine mode description
        if args.stateless:
            mode_desc = "stateless" + (" JSON" if args.json_response else " SSE")
        else:
            mode_desc = "stateful" + (" JSON" if args.json_response else " SSE")
        
        print(f"Starting FMP MCP Server (Streamable HTTP {mode_desc} mode) on http://{args.host}:{args.port}")
        print(f"API Key configured: {'Yes' if os.environ.get('FMP_API_KEY') else 'No - using demo mode'}")
        print(f"Streamable HTTP endpoint: http://{args.host}:{args.port}/mcp/")
        print(f"Note: Use the endpoint URL with trailing slash in MCP Inspector")
        
        # Configure the main mcp instance for the requested mode
        # We need to recreate the FastMCP instance with the correct configuration
        from mcp.server.fastmcp import FastMCP
        
        # Create new FastMCP instance with desired configuration
        streamable_mcp = FastMCP(
            "FMP Financial Data",
            dependencies=["httpx"],
            stateless_http=args.stateless,
            json_response=args.json_response,
            transport_security=transport_security,
        )
        
        # Re-register all tools using the same decorators approach
        # Import tools
        from src.tools.company import get_company_profile, get_company_notes, get_company_news, get_company_earnings_transcript, get_company_transcript_dates, get_company_sec_filings, get_sec_form_text
        from src.tools.statements import (
            get_income_statement,
            get_balance_sheet_statement,
            get_cash_flow_statement,
        )
        from src.tools.search import search_by_symbol, search_by_name
        from src.tools.quote import get_quote, get_quote_change, get_aftermarket_quote
        from src.tools.charts import get_price_change
        from src.tools.analyst import get_ratings_snapshot, get_financial_estimates, get_price_target_news, get_price_target_latest_news
        from src.tools.calendar import (
            get_company_dividends,
            get_dividends_calendar,
            get_earnings_calendar,
            get_ipos_calendar,
            get_splits_calendar,
        )
        from src.tools.indices import get_index_list, get_index_quote
        from src.tools.market_performers import get_biggest_gainers, get_biggest_losers, get_most_active
        from src.tools.market_hours import get_market_hours
        from src.tools.etf import get_etf_sectors, get_etf_countries, get_etf_holdings
        from src.tools.commodities import get_commodities_list, get_commodities_prices, get_historical_price_eod_light
        from src.tools.crypto import get_crypto_list, get_crypto_quote
        from src.tools.forex import get_forex_list, get_forex_quotes
        from src.tools.technical_indicators import get_ema
        from src.tools.universe import get_ticker_universe, get_available_exchanges, get_available_countries, get_available_sectors, get_available_industries
        from src.tools.fundamentals import (
            get_financial_ratios,
            get_financial_ratios_ttm,
            get_key_metrics,
            get_key_metrics_ttm,
            get_financial_growth,
            get_latest_financial_statements,
            get_enterprise_values,
            get_as_reported_financial_statements,
        )
        from src.tools.economics import (
            get_treasury_rates,
            get_economic_indicators,
            get_economic_calendar,
            get_market_risk_premium,
        )
        from src.tools.insider import (
            get_latest_insider_trading,
            search_insider_trading,
            search_insider_trading_by_reporting_name,
            get_latest_senate_disclosures,
            get_latest_house_disclosures,
            get_senate_trades,
            get_house_trades,
            get_senate_trades_by_name,
            get_house_trades_by_name,
            get_latest_institutional_ownership_filings,
            get_institutional_ownership_extract,
        )
        from src.tools.esg import get_esg_disclosures, get_esg_ratings, get_esg_benchmark
        
        # Import resources
        from src.resources.company import get_stock_info_resource, get_stock_peers_resource, get_price_targets_resource
        # get_financial_statement_resource not currently used
        from src.resources.market import get_market_snapshot_resource
        
        # Import prompts
        from src.prompts.templates import (
            company_analysis, financial_statement_analysis, stock_comparison,
            market_outlook, investment_idea_generation, technical_analysis,
            economic_indicator_analysis
        )
        
        # Register tools
        streamable_mcp.tool()(get_company_profile)
        streamable_mcp.tool()(get_company_notes)
        streamable_mcp.tool()(get_company_news)
        streamable_mcp.tool()(get_company_earnings_transcript)
        streamable_mcp.tool()(get_company_transcript_dates)
        streamable_mcp.tool()(get_company_sec_filings)
        streamable_mcp.tool()(get_sec_form_text)
        streamable_mcp.tool()(get_quote)
        streamable_mcp.tool()(get_quote_change)
        streamable_mcp.tool()(get_aftermarket_quote)
        streamable_mcp.tool()(get_price_change)
        streamable_mcp.tool()(get_income_statement)
        streamable_mcp.tool()(get_balance_sheet_statement)
        streamable_mcp.tool()(get_cash_flow_statement)
        streamable_mcp.tool()(search_by_symbol)
        streamable_mcp.tool()(search_by_name)
        streamable_mcp.tool()(get_ratings_snapshot)
        streamable_mcp.tool()(get_financial_estimates)
        streamable_mcp.tool()(get_price_target_news)
        streamable_mcp.tool()(get_price_target_latest_news)
        streamable_mcp.tool()(get_company_dividends)
        streamable_mcp.tool()(get_dividends_calendar)
        streamable_mcp.tool()(get_earnings_calendar)
        streamable_mcp.tool()(get_ipos_calendar)
        streamable_mcp.tool()(get_splits_calendar)
        streamable_mcp.tool()(get_index_list)
        streamable_mcp.tool()(get_index_quote)
        streamable_mcp.tool()(get_biggest_gainers)
        streamable_mcp.tool()(get_biggest_losers)
        streamable_mcp.tool()(get_most_active)
        streamable_mcp.tool()(get_market_hours)
        streamable_mcp.tool()(get_etf_sectors)
        streamable_mcp.tool()(get_etf_countries)
        streamable_mcp.tool()(get_etf_holdings)
        streamable_mcp.tool()(get_commodities_list)
        streamable_mcp.tool()(get_commodities_prices)
        streamable_mcp.tool()(get_historical_price_eod_light)
        streamable_mcp.tool()(get_crypto_list)
        streamable_mcp.tool()(get_crypto_quote)
        streamable_mcp.tool()(get_forex_list)
        streamable_mcp.tool()(get_forex_quotes)
        streamable_mcp.tool()(get_ema)
        streamable_mcp.tool()(get_ticker_universe)
        streamable_mcp.tool()(get_available_exchanges)
        streamable_mcp.tool()(get_available_countries)
        streamable_mcp.tool()(get_available_sectors)
        streamable_mcp.tool()(get_available_industries)
        streamable_mcp.tool()(get_financial_ratios)
        streamable_mcp.tool()(get_financial_ratios_ttm)
        streamable_mcp.tool()(get_key_metrics)
        streamable_mcp.tool()(get_key_metrics_ttm)
        streamable_mcp.tool()(get_financial_growth)
        streamable_mcp.tool()(get_latest_financial_statements)
        streamable_mcp.tool()(get_enterprise_values)
        streamable_mcp.tool()(get_as_reported_financial_statements)
        streamable_mcp.tool()(get_treasury_rates)
        streamable_mcp.tool()(get_economic_indicators)
        streamable_mcp.tool()(get_economic_calendar)
        streamable_mcp.tool()(get_market_risk_premium)
        streamable_mcp.tool()(get_latest_insider_trading)
        streamable_mcp.tool()(search_insider_trading)
        streamable_mcp.tool()(search_insider_trading_by_reporting_name)
        streamable_mcp.tool()(get_latest_senate_disclosures)
        streamable_mcp.tool()(get_latest_house_disclosures)
        streamable_mcp.tool()(get_senate_trades)
        streamable_mcp.tool()(get_house_trades)
        streamable_mcp.tool()(get_senate_trades_by_name)
        streamable_mcp.tool()(get_house_trades_by_name)
        streamable_mcp.tool()(get_latest_institutional_ownership_filings)
        streamable_mcp.tool()(get_institutional_ownership_extract)
        streamable_mcp.tool()(get_esg_disclosures)
        streamable_mcp.tool()(get_esg_ratings)
        streamable_mcp.tool()(get_esg_benchmark)
        
        # Register resources
        streamable_mcp.resource("stock-info://{symbol}")(get_stock_info_resource)
        streamable_mcp.resource("market-snapshot://current")(get_market_snapshot_resource)
        streamable_mcp.resource("stock-peers://{symbol}")(get_stock_peers_resource)
        streamable_mcp.resource("price-targets://{symbol}")(get_price_targets_resource)
        
        # Register prompts
        streamable_mcp.prompt()(company_analysis)
        streamable_mcp.prompt()(financial_statement_analysis)
        streamable_mcp.prompt()(stock_comparison)
        streamable_mcp.prompt()(market_outlook)
        streamable_mcp.prompt()(investment_idea_generation)
        streamable_mcp.prompt()(technical_analysis)
        streamable_mcp.prompt()(economic_indicator_analysis)
        
        # Get the FastMCP streamable HTTP app
        app = streamable_mcp.streamable_http_app()
        
        # Add health check route to the FastMCP app
        from starlette.routing import Route
        async def health_check(request):
            _ = request  # Suppress unused parameter warning
            return JSONResponse({"status": "healthy", "service": "fmp-mcp-server"})
        
        # Insert health check route at the beginning
        health_route = Route("/health", health_check, methods=["GET"])
        app.router.routes.insert(0, health_route)
        
        # Run the server
        uvicorn.run(app, host=args.host, port=args.port)
    else:
        # Run as stdio server
        mcp.run()
