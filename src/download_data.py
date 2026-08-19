import os
import yfinance as yf
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

STOCKS = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]

for ticker in STOCKS:
    print(f"\nDownloading {ticker}...")
    try:
        df = yf.download(ticker, period="max", interval="1d",
                         auto_adjust=False, progress=False)
        if df.empty:
            print(f"No data for {ticker}")
            continue
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.reset_index()
        df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None)
        df = df.sort_values("Date").drop_duplicates("Date")
        path = os.path.join(RAW_DIR, f"{ticker}_raw.csv")
        df.to_csv(path, index=False)
        print(f"Saved {path} | Rows: {len(df)}")
    except Exception as e:
        print(f"Error for {ticker}: {e}")

print("\nDownload completed.")
