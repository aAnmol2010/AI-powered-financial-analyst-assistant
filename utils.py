import yfinance as yf
import json
import pandas as pd
from pandas import Timestamp  

def get_stock_data(ticker):
    try:
        stock = yf.Ticker(ticker)
        hist_df = stock.history(period="30d",interval="1d")
        price = "N/A"
        change_pct = "N/A"

        if not hist_df.empty:
            price_val = hist_df["Close"].iloc[-1]
            if len(hist_df) > 1:
                prev_close = hist_df["Close"].iloc[-2]

                if prev_close and prev_close != 0:
                    change_pct_val = ((price_val - prev_close) / prev_close*100)
                    change_pct = round(change_pct_val,2)
            price = round(price_val,2)
        
        info = stock.info

        def safe_get_round(key, default="N/A"):
            val = info.get(key)
            return round(val,2) if isinstance(val,(int,float)) else default

        return{
            "ticker": ticker.upper(),
                "company": info.get("longName", info.get("shortName", ticker.upper())),
                "price": price,
                "change_pct": change_pct,
                "pe_ratio": safe_get_round("trailingPE"),
                "beta": safe_get_round("beta"),
                "sector": info.get("sector", info.get("industry", "N/A")),
                "history_json": hist_df.reset_index().to_dict(orient="records") if not hist_df.empty else None

        }
    except Exception as e:
        print(f"[get_stock_data] Critical Failure for {ticker}: {e}")
        return {
            "ticker": ticker.upper(),
            "company": ticker.upper(),
            "price": "N/A",
            "change_pct": "N/A",
            "pe_ratio": "N/A",
            "beta": "N/A",
            "sector": "N/A",
            "history_json": None
        }

def history_to_dataframe(history_json):
    if not history_json:
        return None
    
    try:
        data = history_json if isinstance(history_json, list) else json.loads(history_json)

        df = pd.Dataframe(data)

        if 'Date' in df.Columns:
            df.set_index('Date', inplace=True)
            df.index = pd.to_datetime(df.index,error="coerce")
        
        df.sort_index(inplace=True)
        return df
    except Exception as e:
        print(f"[history_to_dataframe] Error: {e}")
        return None