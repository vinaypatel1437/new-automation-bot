# DOGE Hourly Candle Predictor & Alert System (High-Precision Edition)

Predicts whether the **next 1-hour DOGE/USDT candle** will close **green or red** using features from **1m, 5m, 15m, 30m** timeframes and sends an alert only when confidence is high.

> ⚠️ **Reality check**: 100% accuracy is impossible. This package is tuned for **higher precision** (fewer but stronger alerts). Use at your own risk; not financial advice.

---

## Key Differences in This Edition
- **Stricter alert thresholds** (default 0.75) to reduce false positives.
- **Training tuned** for better calibration and generalization (more estimators, lower learning rate, stronger subsampling).
- Telegram alert path is pre-wired; just drop in your token and chat_id.

---

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp config.example.yaml config.yaml
# edit config.yaml: put your TELEGRAM bot token and chat id
```

### Train (or refresh) models
```bash
python fetch_and_train.py --config config.yaml
```

### Run once to test alert
```bash
python run_alert.py --config config.yaml
```

### Schedule hourly (cron)
```cron
59 * * * * cd /path/to/doge_hourly_alert && /path/to/python run_alert.py --config config.yaml >> logs/cron.log 2>&1
```

---

## High-Precision Defaults (inside `config.example.yaml`)
- `prob_threshold_green: 0.75`
- `prob_threshold_red: 0.75`
- `always_send_summary: false`
- Training: `n_estimators: 800`, `learning_rate: 0.03`, `subsample: 0.85`, `colsample_bytree: 0.85`

You can raise thresholds to 0.80–0.85 for even fewer, stronger alerts.

---

## Indicators & Features
- EMAs: 5/8/13/21/34/55/89/144/200 per timeframe
- RSI, Stochastic K/D, MACD (line/signal/hist)
- ATR, Bollinger bands (width/pct), ADX
- OBV, volume SMA and ratios
- Returns & candle anatomy features
- Multi-timeframe stacking over 1m/5m/15m/30m + 1h target

---

## Backtesting
Run:
```bash
python backtest.py --config config.yaml --days 45
```
It prints **Accuracy**, **Brier score**, **AUC** over the rolling window to monitor precision quality.

---

## Security
Keep `config.yaml` private (bot token, chat id).

---

## License
MIT
