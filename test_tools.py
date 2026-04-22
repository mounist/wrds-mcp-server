"""Quick smoke test — call each MCP tool directly and print results."""

import json
from wrds_mcp_server.server import (
    get_stock_price,
    get_fundamentals,
    get_earnings_surprise,
    get_sector_peers,
    get_factor_returns,
)

DIVIDER = "=" * 60


def show(name: str, result: str):
    data = json.loads(result)
    print(f"\n{DIVIDER}")
    print(f"  {name}")
    print(DIVIDER)
    print(f"  Records: {data.get('records', len(data.get('data', [])))}")
    print(f"  Source:  {data.get('source', 'N/A')}")
    print(f"  First record:")
    first = data["data"][0] if data["data"] else {}
    for k, v in first.items():
        print(f"    {k:20s} = {v}")
    print()


def main():
    print("WRDS MCP Server — Tool Smoke Test (mock mode)\n")

    show("get_stock_price('AAPL')",
         get_stock_price("AAPL"))

    show("get_stock_price('JPM', '2024-01-01', '2024-12-31')",
         get_stock_price("JPM", "2024-01-01", "2024-12-31"))

    show("get_fundamentals('JNJ', n_years=3)",
         get_fundamentals("JNJ", n_years=3))

    show("get_earnings_surprise('XOM', n_quarters=4)",
         get_earnings_surprise("XOM", n_quarters=4))

    show("get_sector_peers('WMT', n_peers=3)",
         get_sector_peers("WMT", n_peers=3))

    show("get_factor_returns()",
         get_factor_returns())

    show("get_factor_returns('2024-06-01', '2024-12-31')",
         get_factor_returns("2024-06-01", "2024-12-31"))

    print(f"{DIVIDER}")
    print("  All 5 tools passed!")
    print(DIVIDER)


if __name__ == "__main__":
    main()
