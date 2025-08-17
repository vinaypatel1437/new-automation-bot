import yfinance as yf
import pandas as pd
import xgboost as xgb
import yaml
import joblib
import os, sys

def load_config(path="config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)

def fetch_data(symbol="DOGE-USD", interval="1m", period="7d"):
    data = yf.download(tickers=symbol, interval=interval, period=period)
    data.dropna(inplace=True)
    return data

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

def train_model(df, config):
    df["target"] = (df["Close"].shift(-60) > df["Close"]).astype(int)
    df.dropna(inplace=True)
    X = df[["return","sma_5","sma_15","rsi"]]
    y = df["target"]
    dtrain = xgb.DMatrix(X, label=y)
    params = {
        "objective":"binary:logistic",
        "eval_metric":"logloss",
        "max_depth":config["train"]["max_depth"],
        "eta":config["train"]["learning_rate"],
        "subsample":config["train"]["subsample"],
        "colsample_bytree":config["train"]["colsample_bytree"],
        "seed":config["train"]["random_state"]
    }
    model = xgb.train(params, dtrain, num_boost_round=config["train"]["n_estimators"])
    joblib.dump(model, "doge_model.pkl")
    print("Model trained & saved.")
    return model

if __name__ == "__main__":
    config = load_config()
    df = fetch_data()
    df = add_features(df)
    model = train_model(df, config)
