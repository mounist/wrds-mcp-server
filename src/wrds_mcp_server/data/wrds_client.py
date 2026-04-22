"""WRDS database client — all SQL queries live here."""

import wrds
import pandas as pd


class WRDSClient:
    def __init__(self, username: str):
        self.db = wrds.Connection(wrds_username=username)

    def get_stock_price(
        self, ticker: str, start_date: str | None = None, end_date: str | None = None
    ) -> list[dict]:
        """Monthly prices and returns from CRSP."""
        where = "WHERE b.ticker = %(ticker)s"
        params: dict = {"ticker": ticker.upper()}
        if start_date:
            where += " AND a.date >= %(start_date)s"
            params["start_date"] = start_date
        if end_date:
            where += " AND a.date <= %(end_date)s"
            params["end_date"] = end_date

        sql = f"""
            SELECT a.date, a.permno, b.ticker, b.comnam,
                   a.prc AS price, a.ret AS return, a.shrout, a.vol AS volume
            FROM crsp.msf AS a
            JOIN crsp.msenames AS b
              ON a.permno = b.permno
             AND a.date BETWEEN b.namedt AND b.nameendt
            {where}
            ORDER BY a.date DESC
            LIMIT 60
        """
        df = self.db.raw_sql(sql, params=params)
        df["date"] = df["date"].astype(str)
        return df.to_dict(orient="records")

    def get_fundamentals(self, ticker: str, n_years: int = 5) -> list[dict]:
        """Annual fundamentals from Compustat."""
        sql = """
            SELECT a.gvkey, a.datadate, b.tic AS ticker,
                   a.revt AS revenue, a.ni AS net_income,
                   a.at AS total_assets, a.lt AS total_liabilities,
                   a.ceq AS equity,
                   CASE WHEN a.revt > 0 THEN a.ni / a.revt END AS net_margin,
                   CASE WHEN a.ceq > 0 THEN a.ni / a.ceq END AS roe,
                   CASE WHEN a.at > 0 THEN a.lt / a.at END AS leverage
            FROM comp.funda AS a
            JOIN comp.security AS b ON a.gvkey = b.gvkey
            WHERE b.tic = %(ticker)s
              AND a.indfmt = 'INDL' AND a.datafmt = 'STD'
              AND a.popsrc = 'D' AND a.consol = 'C'
            ORDER BY a.datadate DESC
            LIMIT %(n_years)s
        """
        df = self.db.raw_sql(sql, params={"ticker": ticker.upper(), "n_years": n_years})
        df["datadate"] = df["datadate"].astype(str)
        return df.to_dict(orient="records")

    def get_earnings_surprise(self, ticker: str, n_quarters: int = 8) -> list[dict]:
        """EPS actual vs consensus from IBES."""
        sql = """
            SELECT a.ticker, a.statpers AS period, a.fpedats AS fiscal_end,
                   a.meanest AS consensus_eps, b.value AS actual_eps,
                   b.value - a.meanest AS surprise,
                   CASE WHEN a.stdev > 0
                        THEN (b.value - a.meanest) / a.stdev
                   END AS sue
            FROM ibes.statsumu_epsus AS a
            JOIN ibes.actu_epsus AS b
              ON a.ticker = b.ticker AND a.fpedats = b.pends
            WHERE a.ticker = %(ticker)s
              AND a.fpi = '6'
              AND a.statpers = a.fpedats
              AND b.pdicity = 'QTR'
            ORDER BY a.fpedats DESC
            LIMIT %(n_quarters)s
        """
        df = self.db.raw_sql(
            sql, params={"ticker": ticker.upper(), "n_quarters": n_quarters}
        )
        for col in ["period", "fiscal_end"]:
            if col in df.columns:
                df[col] = df[col].astype(str)
        return df.to_dict(orient="records")

    def get_sector_peers(self, ticker: str, n_peers: int = 5) -> list[dict]:
        """Same-SIC peer comparison with key metrics."""
        # First get the SIC code for this ticker
        sic_sql = """
            SELECT a.sich
            FROM comp.funda AS a
            JOIN comp.security AS b ON a.gvkey = b.gvkey
            WHERE b.tic = %(ticker)s
              AND a.indfmt = 'INDL' AND a.datafmt = 'STD'
              AND a.popsrc = 'D' AND a.consol = 'C'
              AND a.sich IS NOT NULL
            ORDER BY a.datadate DESC
            LIMIT 1
        """
        sic_df = self.db.raw_sql(sic_sql, params={"ticker": ticker.upper()})
        if sic_df.empty:
            return []
        sic = int(sic_df.iloc[0]["sich"])

        peers_sql = """
            SELECT b.tic AS ticker, a.revt AS revenue, a.ni AS net_income,
                   a.at AS total_assets,
                   CASE WHEN a.revt > 0 THEN a.ni / a.revt END AS net_margin,
                   CASE WHEN a.ceq > 0 THEN a.ni / a.ceq END AS roe,
                   a.sich AS sic_code
            FROM comp.funda AS a
            JOIN comp.security AS b ON a.gvkey = b.gvkey
            WHERE a.sich = %(sic)s
              AND a.indfmt = 'INDL' AND a.datafmt = 'STD'
              AND a.popsrc = 'D' AND a.consol = 'C'
              AND a.datadate = (
                  SELECT MAX(c.datadate) FROM comp.funda AS c
                  WHERE c.gvkey = a.gvkey
                    AND c.indfmt = 'INDL' AND c.datafmt = 'STD'
                    AND c.popsrc = 'D' AND c.consol = 'C'
              )
            ORDER BY a.revt DESC NULLS LAST
            LIMIT %(limit)s
        """
        df = self.db.raw_sql(peers_sql, params={"sic": sic, "limit": n_peers + 1})
        return df.to_dict(orient="records")

    def get_factor_returns(
        self, start_date: str | None = None, end_date: str | None = None
    ) -> list[dict]:
        """Fama-French monthly factor returns."""
        where = "WHERE 1=1"
        params: dict = {}
        if start_date:
            where += " AND date >= %(start_date)s"
            params["start_date"] = start_date
        if end_date:
            where += " AND date <= %(end_date)s"
            params["end_date"] = end_date

        sql = f"""
            SELECT date, mktrf, smb, hml, rf, umd
            FROM ff.factors_monthly
            {where}
            ORDER BY date DESC
            LIMIT 60
        """
        df = self.db.raw_sql(sql, params=params)
        df["date"] = df["date"].astype(str)
        return df.to_dict(orient="records")
