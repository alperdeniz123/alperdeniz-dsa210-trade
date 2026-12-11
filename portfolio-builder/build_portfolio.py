"""
Rebuild Alper's daily portfolio from midas_transactions.csv and label each day up/down.

Midas only gives the TL/$ amount of each trade, not the number of shares, so the
share count is estimated as amount / closing price on the trade date.

Usage (needs internet):
    pip install yfinance pandas
    python build_portfolio.py            # reads midas_transactions.csv in the same folder
Output:
    portfolio_daily.csv  -> one row per trading day
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
TX_FILE = HERE / "midas_transactions.csv"
OUT_FILE = HERE / "portfolio_daily.csv"

# Midas ticker -> Yahoo Finance ticker
YAHOO = {
    "NVDA": "NVDA", "AVGO": "AVGO", "LLY": "LLY", "AAPL": "AAPL", "ASML": "ASML",
    "TSM": "TSM", "ORCL": "ORCL",
    "ASTOR": "ASTOR.IS", "FROTO": "FROTO.IS", "GARAN": "GARAN.IS",
    "AKBNK": "AKBNK.IS", "PAHOL": "PAHOL.IS", "NETGL": "NETGL.IS",
}
FX = "TRY=X"      # USD/TRY
BIST = "XU100.IS"  # market benchmark
FULL_SELL_LEFTOVER = 0.20  # if under 20% of the position is left after a sell, treat it as fully sold


def load_prices(tickers, start, end, fetch=None):
    if fetch is None:
        import yfinance as yf
        fetch = lambda t, s, e: yf.download(t, start=s, end=e, auto_adjust=False, progress=False)["Close"]
    px = fetch(tickers, start, end)
    full_index = pd.date_range(start, end, freq="D")
    return px.reindex(full_index).ffill()  # weekends/holidays use the last close


def build(tx, px):
    # a partly filled IPO ("remainder expired") still bought shares
    tx = tx[tx["status"].isin(["done", "remainder_expired"]) & tx["ticker"].isin(YAHOO)].copy()
    tx["date"] = pd.to_datetime(tx["date"])
    shares = {t: 0.0 for t in YAHOO}
    flows = tx[tx["type"].isin(["buy", "sell", "dividend_reinvest", "ipo"])].sort_values("date")
    holdings = []  # (date, ticker, shares after that day's trades)
    for _, r in flows.iterrows():
        t, d = r["ticker"], r["date"]
        p = px.at[d, YAHOO[t]]
        if pd.isna(p) or p <= 0:
            print(f"no price for {t} on {d.date()}, skipped", file=sys.stderr)
            continue
        q = r["amount"] / p
        if r["type"] == "sell":
            before = shares[t]
            shares[t] = max(before - q, 0.0)
            if before > 0 and shares[t] / before < FULL_SELL_LEFTOVER:
                shares[t] = 0.0
        else:
            shares[t] += q
        holdings.append((d, t, shares[t]))

    h = pd.DataFrame(holdings, columns=["date", "ticker", "shares"])
    h = h.groupby(["date", "ticker"]).last()["shares"].unstack().reindex(index=px.index, columns=list(YAHOO)).ffill().fillna(0.0)

    usd_cols = [t for t in YAHOO if not YAHOO[t].endswith(".IS")]
    fx = px[FX]
    val_try = pd.DataFrame(index=px.index)
    ret_local = pd.DataFrame(index=px.index)
    for t in YAHOO:
        price = px[YAHOO[t]] if YAHOO[t] in px else pd.Series(float("nan"), index=px.index)
        conv = fx if t in usd_cols else 1.0
        val_try[t] = h[t] * price * conv
        ret_local[t] = price.pct_change(fill_method=None)  # price return in the stock's own currency

    # Return of what was held at the previous close, so deposits and trades don't count as gains.
    w = val_try.shift(1)
    total_prev = w.sum(axis=1)
    port_ret = (w * ret_local).sum(axis=1) / total_prev.where(total_prev > 0)

    out = pd.DataFrame({
        "value_try": val_try.sum(axis=1).round(2),
        "daily_return_pct": (port_ret * 100).round(3),
        "bist100_return_pct": (px[BIST].pct_change(fill_method=None) * 100).round(3),
        "usdtry": fx.round(4),
    })
    out["trading_day"] = ret_local.abs().sum(axis=1) > 0
    out.loc[~out["trading_day"], "daily_return_pct"] = pd.NA
    out["direction"] = pd.NA
    out.loc[out["daily_return_pct"] > 0, "direction"] = "up"
    out.loc[out["daily_return_pct"] < 0, "direction"] = "down"
    out.loc[out["value_try"] <= 0, ["daily_return_pct", "direction"]] = pd.NA
    for t in YAHOO:
        out[f"shares_{t}"] = h[t].round(4)
    out.index.name = "date"
    return out


if __name__ == "__main__":
    tx = pd.read_csv(TX_FILE)
    start = (pd.to_datetime(tx["date"]).min() - pd.Timedelta(days=7)).strftime("%Y-%m-%d")
    end = pd.Timestamp.today().strftime("%Y-%m-%d")
    px = load_prices(list(YAHOO.values()) + [FX, BIST], start, end)
    out = build(tx, px)
    out.to_csv(OUT_FILE)
    days = out["direction"].value_counts()
    print(f"saved {OUT_FILE.name}: {len(out)} days, {days.get('up', 0)} up, {days.get('down', 0)} down")
