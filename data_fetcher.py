import yfinance as yf
import feedparser
import urllib.request
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()


def get_historical(usdinr=84.0):
    """1-year daily closes for Gold & Silver in INR, plus return stats."""
    try:
        hist = yf.download(["GC=F", "SI=F"], period="1y", progress=False, auto_adjust=True)
        close = hist["Close"].dropna()

        gold_usd  = close["GC=F"].dropna()
        silver_usd = close["SI=F"].dropna()

        # Convert to INR
        gold_inr   = (gold_usd   / 31.1035) * 10    * usdinr   # per 10g
        silver_inr = (silver_usd / 31.1035) * 1000  * usdinr   # per kg

        def returns(series):
            cur = series.iloc[-1]
            def pct(n):
                past = series.iloc[-n] if len(series) >= n else series.iloc[0]
                return round((cur - past) / past * 100, 1)
            return {"1M": pct(21), "3M": pct(63), "6M": pct(126), "1Y": pct(252)}

        return {
            "gold_dates":   gold_inr.index.strftime("%Y-%m-%d").tolist(),
            "gold_inr_hist": [round(x) for x in gold_inr.tolist()],
            "silver_inr_hist": [round(x) for x in silver_inr.tolist()],
            "gold_returns":   returns(gold_inr),
            "silver_returns": returns(silver_inr),
        }
    except Exception as e:
        return {"hist_error": str(e)}


def get_prices():
    try:
        tickers = yf.download(
            ["GC=F", "SI=F", "^TNX", "DX-Y.NYB", "^VIX", "USDINR=X"],
            period="5d",
            progress=False,
            auto_adjust=True
        )
        close = tickers["Close"]

        def latest(symbol):
            try:
                return round(float(close[symbol].dropna().iloc[-1]), 2)
            except Exception:
                return None

        gold_usd = latest("GC=F")
        silver_usd = latest("SI=F")
        usdinr = latest("USDINR=X") or 84.0

        # INR conversions
        # Gold: 1 troy oz = 31.1035g → price per 10g
        gold_inr_10g = round((gold_usd / 31.1035) * 10 * usdinr) if gold_usd else None
        # Silver: 1 troy oz = 31.1035g → price per kg
        silver_inr_kg = round((silver_usd / 31.1035) * 1000 * usdinr) if silver_usd else None

        gs_ratio = round(gold_usd / silver_usd, 1) if gold_usd and silver_usd else None

        return {
            "gold_price_usd": gold_usd or "N/A",
            "silver_price_usd": silver_usd or "N/A",
            "gold_inr_per_10g": gold_inr_10g or "N/A",
            "silver_inr_per_kg": silver_inr_kg or "N/A",
            "usdinr_rate": usdinr,
            "treasury_10y_yield": latest("^TNX") or "N/A",
            "usd_index": latest("DX-Y.NYB") or "N/A",
            "vix": latest("^VIX") or "N/A",
            "gold_silver_ratio": gs_ratio or "N/A",
        }
    except Exception as e:
        return {
            "gold_price_usd": "N/A", "silver_price_usd": "N/A",
            "gold_inr_per_10g": "N/A", "silver_inr_per_kg": "N/A",
            "usdinr_rate": 84.0, "treasury_10y_yield": "N/A",
            "usd_index": "N/A", "vix": "N/A", "gold_silver_ratio": "N/A",
            "prices_error": str(e),
        }


def get_cpi():
    try:
        url = "https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SA0"
        headers = {"Content-type": "application/json"}
        data = json.dumps({
            "seriesid": ["CUUR0000SA0"],
            "startyear": str(datetime.now().year - 1),
            "endyear": str(datetime.now().year)
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as response:
            result = json.loads(response.read())
        series_data = result["Results"]["series"][0]["data"]
        latest_val = float(series_data[0]["value"])
        year_ago_val = float(series_data[12]["value"]) if len(series_data) > 12 else None
        yoy = round(((latest_val - year_ago_val) / year_ago_val) * 100, 2) if year_ago_val else "N/A"
        return {"cpi_inflation": yoy, "cpi_period": f"{series_data[0]['periodName']} {series_data[0]['year']}"}
    except Exception as e:
        return {"cpi_inflation": "N/A", "cpi_period": "N/A"}


def get_news():
    headlines = []
    rss_feeds = [
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=GC=F&region=US&lang=en-US",
        "https://news.google.com/rss/search?q=gold+silver+price+inflation&hl=en-US&gl=US&ceid=US:en",
    ]
    for feed_url in rss_feeds:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:3]:
                title = entry.get("title", "").strip()
                if title and title not in headlines:
                    headlines.append(title)
            if len(headlines) >= 5:
                break
        except Exception:
            continue
    return headlines[:5] if headlines else ["No recent headlines available"]


def get_all_data():
    prices   = get_prices()
    cpi_data = get_cpi()
    news     = get_news()
    usdinr   = prices.get("usdinr_rate", 84.0)
    hist     = get_historical(usdinr)
    return {
        **prices, **cpi_data, **hist,
        "news_headlines": news,
        "fetched_at": datetime.now().strftime("%d %b %Y, %H:%M")
    }
