import yfinance as yf
import pandas as pd
import xgboost as xgb
import joblib
import yaml
import requests
from datetime import datetime

def load_config(path="config.yaml"):
    import yaml
    with open(path, "r") as f:
        return yaml.safe_load(f)

def add_features(df):
    df["return"] = df["Close"].pct_change()
    df["sma_5"] = df["Close"].rolling(5).mean()
    df["sma_15"] = df["Close"].rolling(15).mean()
    df["rsi"] = compute_rsi(df["Close"], 14)
    df.dropna(inplace=True)
    return df

def compute_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def send_telegram(msg, config):
    if not config["alerts"]["enable_telegram"]:
        return
    token = config["alerts"]["telegram_bot_token"]
    chat_id = config["alerts"]["telegram_chat_id"]
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": msg}
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print("Telegram error:", e)

if __name__ == "__main__":
    config = load_config()
    df = yf.download("DOGE-USD", interval="1m", period="2d")
    df = add_features(df)
    model = joblib.load("doge_model.pkl")
    X = df[["return","sma_5","sma_15","rsi"]].iloc[-1:]
    dtest = xgb.DMatrix(X)
    prob = model.predict(dtest)[0]

    msg = None
    if prob >= config["alerts"]["prob_threshold_green"]:
        msg = f"DOGE Hourly Prediction: GREEN ↑ (p={prob:.2f}) at {datetime.utcnow()} UTC"
    elif prob <= (1 - config["alerts"]["prob_threshold_red"]):
        msg = f"DOGE Hourly Prediction: RED ↓ (p={1-prob:.2f}) at {datetime.utcnow()} UTC"

    if msg:
        print(msg)
        send_telegram(msg, config)
    else:
        print("No high-confidence signal this hour.")
