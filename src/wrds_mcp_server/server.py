"""WRDS MCP Server — exposes financial data tools via Model Context Protocol."""

import json
from mcp.server.fastmcp import FastMCP
from wrds_mcp_server.config import get_client

mcp = FastMCP(
    "wrds-mcp-server",
    instructions="Financial data tools powered by WRDS (Wharton Research Data Services)",
)


def _json(data) -> str:
    return json.dumps(data, indent=2, default=str)


@mcp.tool()
def get_stock_price(
    ticker: str,
    start_date: str | None = None,
    end_date: str | None = None,
) -> str:
    """Get monthly stock prices and returns from CRSP.

    Args:
        ticker: Stock ticker symbol (e.g. AAPL, JPM)
        start_date: Start date in YYYY-MM-DD format (optional, defaults to last 5 years)
        end_date: End date in YYYY-MM-DD format (optional, defaults to today)

    Returns:
        JSON array of monthly records with date, price, return, volume, shares outstanding.
    """
    client = get_client()
    data = client.get_stock_price(ticker, start_date, end_date)
    return _json({"ticker": ticker.upper(), "source": "CRSP", "records": len(data), "data": data})


@mcp.tool()
def get_fundamentals(
    ticker: str,
    n_years: int = 5,
) -> str:
    """Get annual financial fundamentals from Compustat.

    Args:
        ticker: Stock ticker symbol (e.g. AAPL, JPM)
        n_years: Number of years of data (default 5)

    Returns:
        JSON array with revenue, net income, total assets, margins, ROE, leverage per year.
    """
    client = get_client()
    data = client.get_fundamentals(ticker, n_years)
    return _json({"ticker": ticker.upper(), "source": "Compustat", "records": len(data), "data": data})


@mcp.tool()
def get_earnings_surprise(
    ticker: str,
    n_quarters: int = 8,
) -> str:
    """Get quarterly earnings surprises from IBES.

    Args:
        ticker: Stock ticker symbol (e.g. AAPL, JPM)
        n_quarters: Number of quarters (default 8)

    Returns:
        JSON array with consensus EPS, actual EPS, surprise, and standardized unexpected earnings (SUE).
    """
    client = get_client()
    data = client.get_earnings_surprise(ticker, n_quarters)
    return _json({"ticker": ticker.upper(), "source": "IBES", "records": len(data), "data": data})


@mcp.tool()
def get_sector_peers(
    ticker: str,
    n_peers: int = 5,
) -> str:
    """Get same-sector peer companies with key financial metrics.

    Args:
        ticker: Stock ticker symbol (e.g. AAPL, JPM)
        n_peers: Number of peer companies to return (default 5)

    Returns:
        JSON array of peers in the same SIC industry with revenue, margins, ROE.
    """
    client = get_client()
    data = client.get_sector_peers(ticker, n_peers)
    return _json({"ticker": ticker.upper(), "source": "Compustat", "records": len(data), "data": data})


@mcp.tool()
def get_factor_returns(
    start_date: str | None = None,
    end_date: str | None = None,
) -> str:
    """Get Fama-French monthly factor returns.

    Args:
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)

    Returns:
        JSON array of monthly Mkt-RF, SMB, HML, RF, and UMD (momentum) factor returns.
    """
    client = get_client()
    data = client.get_factor_returns(start_date, end_date)
    return _json({"source": "Fama-French", "records": len(data), "data": data})


def main():
    mcp.run()


if __name__ == "__main__":
    main()
