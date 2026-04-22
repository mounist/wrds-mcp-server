"""Mock client returning realistic sample data for demo mode."""

import random
from datetime import date, timedelta


def _monthly_dates(n: int, end: date | None = None) -> list[str]:
    d = end or date(2025, 3, 31)
    dates = []
    for _ in range(n):
        dates.append(d.isoformat())
        # go back ~1 month
        d = (d.replace(day=1) - timedelta(days=1))
        d = d.replace(day=min(28, d.day))
    return dates


MOCK_STOCKS = {
    "AAPL": {"name": "APPLE INC", "permno": 14593, "sic": 3571, "sector": "Technology",
             "price": 185.0, "rev": 383285, "ni": 96995, "assets": 352583, "equity": 62146},
    "JPM":  {"name": "JPMORGAN CHASE & CO", "permno": 47896, "sic": 6020, "sector": "Financials",
             "price": 195.0, "rev": 154034, "ni": 49552, "assets": 3875393, "equity": 303082},
    "JNJ":  {"name": "JOHNSON & JOHNSON", "permno": 22111, "sic": 2834, "sector": "Healthcare",
             "price": 155.0, "rev": 85159, "ni": 14178, "assets": 187378, "equity": 68774},
    "XOM":  {"name": "EXXON MOBIL CORP", "permno": 11850, "sic": 2911, "sector": "Energy",
             "price": 105.0, "rev": 344582, "ni": 36010, "assets": 376317, "equity": 204802},
    "WMT":  {"name": "WALMART INC", "permno": 55976, "sic": 5311, "sector": "Consumer Staples",
             "price": 165.0, "rev": 611289, "ni": 15511, "assets": 252399, "equity": 83861},
}


class MockClient:
    def _get_info(self, ticker: str) -> dict:
        return MOCK_STOCKS.get(ticker.upper(), MOCK_STOCKS["AAPL"])

    def get_stock_price(
        self, ticker: str, start_date: str | None = None, end_date: str | None = None
    ) -> list[dict]:
        info = self._get_info(ticker)
        dates = _monthly_dates(12)
        price = info["price"]
        rows = []
        for d in dates:
            ret = round(random.uniform(-0.08, 0.10), 4)
            rows.append({
                "date": d,
                "permno": info["permno"],
                "ticker": ticker.upper(),
                "comnam": info["name"],
                "price": round(price, 2),
                "return": ret,
                "shrout": random.randint(10000, 20000) * 1000,
                "volume": random.randint(50, 300) * 1_000_000,
            })
            price *= (1 - ret)  # walk backward
        return rows

    def get_fundamentals(self, ticker: str, n_years: int = 5) -> list[dict]:
        info = self._get_info(ticker)
        rows = []
        rev, ni, assets, equity = info["rev"], info["ni"], info["assets"], info["equity"]
        liab = assets - equity
        for i in range(n_years):
            year = 2024 - i
            rows.append({
                "ticker": ticker.upper(),
                "datadate": f"{year}-12-31",
                "revenue": round(rev),
                "net_income": round(ni),
                "total_assets": round(assets),
                "total_liabilities": round(liab),
                "equity": round(equity),
                "net_margin": round(ni / rev, 4) if rev else None,
                "roe": round(ni / equity, 4) if equity else None,
                "leverage": round(liab / assets, 4) if assets else None,
            })
            # drift backwards
            growth = random.uniform(0.02, 0.08)
            rev /= (1 + growth)
            ni /= (1 + growth * 1.2)
            assets /= (1 + growth * 0.5)
            equity /= (1 + growth * 0.3)
            liab = assets - equity
        return rows

    def get_earnings_surprise(self, ticker: str, n_quarters: int = 8) -> list[dict]:
        base_eps = {"AAPL": 1.46, "JPM": 4.44, "JNJ": 2.35, "XOM": 2.14, "WMT": 1.53}
        eps = base_eps.get(ticker.upper(), 1.50)
        rows = []
        d = date(2025, 3, 31)
        for _ in range(n_quarters):
            actual = round(eps + random.uniform(-0.15, 0.25), 2)
            consensus = round(eps + random.uniform(-0.05, 0.05), 2)
            surprise = round(actual - consensus, 2)
            stdev = round(random.uniform(0.05, 0.15), 2)
            rows.append({
                "ticker": ticker.upper(),
                "fiscal_end": d.isoformat(),
                "consensus_eps": consensus,
                "actual_eps": actual,
                "surprise": surprise,
                "sue": round(surprise / stdev, 2) if stdev else None,
            })
            d = (d.replace(day=1) - timedelta(days=1))
            d = (d.replace(day=1) - timedelta(days=1))
            d = (d.replace(day=1) - timedelta(days=1))
            d = d.replace(day=min(28, d.day))
            eps *= random.uniform(0.95, 1.02)
        return rows

    def get_sector_peers(self, ticker: str, n_peers: int = 5) -> list[dict]:
        info = self._get_info(ticker)
        sic = info["sic"]
        # Return the target ticker plus some synthetic peers
        peers = [ticker.upper()]
        peer_names = ["PEER_A", "PEER_B", "PEER_C", "PEER_D", "PEER_E", "PEER_F", "PEER_G"]
        for p in peer_names[:n_peers]:
            peers.append(p)
        rows = []
        for i, t in enumerate(peers):
            scale = 1.0 if i == 0 else random.uniform(0.3, 1.5)
            rev = info["rev"] * scale
            ni = info["ni"] * scale * random.uniform(0.7, 1.3)
            assets = info["assets"] * scale
            equity = info["equity"] * scale
            rows.append({
                "ticker": t,
                "revenue": round(rev),
                "net_income": round(ni),
                "total_assets": round(assets),
                "net_margin": round(ni / rev, 4) if rev else None,
                "roe": round(ni / equity, 4) if equity else None,
                "sic_code": sic,
            })
        return rows

    def get_factor_returns(
        self, start_date: str | None = None, end_date: str | None = None
    ) -> list[dict]:
        dates = _monthly_dates(12)
        rows = []
        for d in dates:
            rows.append({
                "date": d,
                "mktrf": round(random.uniform(-0.04, 0.05), 4),
                "smb": round(random.uniform(-0.03, 0.03), 4),
                "hml": round(random.uniform(-0.03, 0.03), 4),
                "rf": round(random.uniform(0.003, 0.005), 4),
                "umd": round(random.uniform(-0.04, 0.04), 4),
            })
        return rows
