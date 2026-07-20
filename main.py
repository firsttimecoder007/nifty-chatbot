from fastapi import FastAPI
import yfinance as yf

app = FastAPI()

INDEX_MAP = {
    "nifty50": "^NSEI",
    "banknifty": "^NSEBANK",
    "sensex": "^BSESN",
}

@app.get("/")
def home():
    return {"status": "running"}

@app.get("/index-data")
def get_index_data(index: str = "nifty50"):
    ticker_symbol = INDEX_MAP.get(index.lower())
    if not ticker_symbol:
        return {"error": f"Unknown index '{index}'. Try nifty50, banknifty, or sensex."}

    ticker = yf.Ticker(ticker_symbol)
    hist = ticker.history(period="5d")

    if hist.empty:
        return {"error": "No data available right now."}

    latest = hist.iloc[-1]
    prev_close = hist.iloc[-2]["Close"] if len(hist) > 1 else latest["Close"]
    change = latest["Close"] - prev_close
    pct_change = (change / prev_close) * 100

    return {
        "index": index,
        "current_price": round(latest["Close"], 2),
        "change": round(change, 2),
        "percent_change": round(pct_change, 2),
        "day_high": round(latest["High"], 2),
        "day_low": round(latest["Low"], 2),
        "trend": "up" if change > 0 else "down" if change < 0 else "flat",
        "last_5_days_close": [round(x, 2) for x in hist["Close"].tolist()],
    }