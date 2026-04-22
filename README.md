# wrds-mcp-server

An MCP server that exposes [WRDS](https://wrds-www.wharton.upenn.edu/) (Wharton Research Data Services) financial data as tools for Claude and other LLM applications.

## Tools

| Tool | Source | Description |
|------|--------|-------------|
| `get_stock_price` | CRSP | Monthly stock prices and returns |
| `get_fundamentals` | Compustat | Annual revenue, earnings, margins, ROE, leverage |
| `get_earnings_surprise` | IBES | Quarterly EPS actual vs consensus, with SUE |
| `get_sector_peers` | Compustat | Same-SIC peer comparison with key metrics |
| `get_factor_returns` | Fama-French | Monthly Mkt-RF, SMB, HML, RF, UMD factors |

## Setup

```bash
# Clone and install
git clone https://github.com/youruser/wrds-mcp-server.git
cd wrds-mcp-server
pip install -e .

# To use real WRDS data (requires WRDS account):
pip install -e ".[wrds]"
```

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `WRDS_USERNAME` | No | Your WRDS username. If not set, mock mode is used. |
| `DATA_MODE` | No | `wrds` or `mock` (auto-detected from WRDS_USERNAME) |

## Usage with Claude Desktop

Add to your Claude Desktop config (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "wrds": {
      "command": "python",
      "args": ["-m", "wrds_mcp_server.server"],
      "cwd": "/path/to/wrds-mcp-server",
      "env": {
        "WRDS_USERNAME": "your_username"
      }
    }
  }
}
```

Or if installed as a package:

```json
{
  "mcpServers": {
    "wrds": {
      "command": "wrds-mcp-server",
      "env": {
        "WRDS_USERNAME": "your_username"
      }
    }
  }
}
```

## Usage with Claude Code

```bash
# Add as MCP server
claude mcp add wrds -- python -m wrds_mcp_server.server

# Or with WRDS credentials
WRDS_USERNAME=your_username claude mcp add wrds -- python -m wrds_mcp_server.server
```

## Demo Mode (No WRDS Account Needed)

Without `WRDS_USERNAME`, the server runs in mock mode with realistic sample data for AAPL, JPM, JNJ, XOM, and WMT.

```bash
# Run in mock mode
python -m wrds_mcp_server.server
```

## Sample Tool Outputs

### get_stock_price("AAPL")

```json
{
  "ticker": "AAPL",
  "source": "CRSP",
  "records": 12,
  "data": [
    {
      "date": "2025-03-31",
      "permno": 14593,
      "ticker": "AAPL",
      "comnam": "APPLE INC",
      "price": 185.0,
      "return": 0.0342,
      "shrout": 15204000000,
      "volume": 187000000
    }
  ]
}
```

### get_fundamentals("AAPL")

```json
{
  "ticker": "AAPL",
  "source": "Compustat",
  "records": 5,
  "data": [
    {
      "ticker": "AAPL",
      "datadate": "2024-12-31",
      "revenue": 383285,
      "net_income": 96995,
      "total_assets": 352583,
      "total_liabilities": 290437,
      "equity": 62146,
      "net_margin": 0.2531,
      "roe": 1.5608,
      "leverage": 0.8237
    }
  ]
}
```

### get_earnings_surprise("AAPL")

```json
{
  "ticker": "AAPL",
  "source": "IBES",
  "records": 8,
  "data": [
    {
      "ticker": "AAPL",
      "fiscal_end": "2025-03-31",
      "consensus_eps": 1.48,
      "actual_eps": 1.58,
      "surprise": 0.10,
      "sue": 1.43
    }
  ]
}
```

### get_factor_returns()

```json
{
  "source": "Fama-French",
  "records": 12,
  "data": [
    {
      "date": "2025-03-31",
      "mktrf": 0.0215,
      "smb": -0.0102,
      "hml": 0.0078,
      "rf": 0.0043,
      "umd": 0.0156
    }
  ]
}
```

## Project Structure

```
wrds-mcp-server/
├── src/wrds_mcp_server/
│   ├── server.py            # MCP server — tool definitions
│   ├── config.py             # Environment config, client factory
│   └── data/
│       ├── wrds_client.py    # Real WRDS SQL queries
│       └── mock_client.py    # Mock data for demo
├── pyproject.toml
└── README.md
```

## License

MIT
