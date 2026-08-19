import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
OUT_DIR = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)

def create_features(ticker):
    src = os.path.join(RAW_DIR, f"{ticker}_raw.csv")
    dst = os.path.join(OUT_DIR, f"{ticker}_features.csv")
    if not os.path.exists(src):
        print(f"Missing: {src}")
        return

    df = pd.read_csv(src)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date")

    df["Price_Change"] = df["Close"] - df["Open"]
    df["High_Low_Range"] = df["High"] - df["Low"]
    df["Daily_Return"] = df["Close"].pct_change()
    df["Daily_Return_%"] = df["Daily_Return"] * 100
    df["Log_Return"] = np.log(df["Close"] / df["Close"].shift(1))

    for w in [5, 10, 20, 50, 100, 200]:
        df[f"MA_{w}"] = df["Close"].rolling(w).mean()

    df["EMA_12"] = df["Close"].ewm(span=12, adjust=False).mean()
    df["EMA_26"] = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = df["EMA_12"] - df["EMA_26"]
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Histogram"] = df["MACD"] - df["MACD_Signal"]

    for w in [5, 10, 20]:
        df[f"Momentum_{w}"] = df["Close"] - df["Close"].shift(w)
        df[f"Volatility_{w}"] = df["Daily_Return"].rolling(w).std()

    df["Volume_Change"] = df["Volume"].pct_change()
    df["Volume_MA_5"] = df["Volume"].rolling(5).mean()
    df["Volume_MA_20"] = df["Volume"].rolling(20).mean()
    df["Relative_Volume"] = df["Volume"] / df["Volume_MA_20"]
    df["Price_vs_MA_20"] = df["Close"] / df["MA_20"]
    df["Price_vs_MA_50"] = df["Close"] / df["MA_50"]

    denom = (df["High"] - df["Low"]).replace(0, np.nan)
    df["Daily_Position"] = (df["Close"] - df["Low"]) / denom

    for lag in [1, 2, 3, 5]:
        df[f"Close_Lag_{lag}"] = df["Close"].shift(lag)
    for lag in [1, 2, 3]:
        df[f"Return_Lag_{lag}"] = df["Daily_Return"].shift(lag)

    df["Next_Close"] = df["Close"].shift(-1)
    df["Target"] = (df["Next_Close"] > df["Close"]).astype(int)
    df["Trend"] = np.where(df["Next_Close"] > df["Close"], "UP", "DOWN")

    df = df.replace([np.inf, -np.inf], np.nan).dropna()
    df.to_csv(dst, index=False)
    print(f"{ticker}: {len(df)} rows, {len(df.columns)} columns -> {dst}")

if __name__ == "__main__":
    for ticker in ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]:
        create_features(ticker)
    print("\nFeature engineering completed.")
