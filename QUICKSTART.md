# Quick Start Guide

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Basic Usage

### 1. Train the model once

```bash
python main.py --mode train
```

This will:
- Fetch BTC price and Bitfinex shorts data
- Create 30+ features
- Train an SVR model
- Save the model to `models/smart_money_model.pkl`
- Generate predictions and save to `results/train_results.csv`

### 2. Run a backtest

```bash
python main.py --mode backtest
```

This will:
- Train on historical data (first 70%)
- Test on recent data (last 30%)
- Generate equity curves and performance metrics
- Save results to `results/backtest_results.csv`

### 3. Run walk-forward backtest

```bash
python main.py --mode walk-forward
```

This will:
- Continuously retrain the model on rolling windows
- Test on out-of-sample periods
- Generate comprehensive performance metrics
- Show how the model adapts over time

### 4. Run continuously (recommended)

```bash
make run
# or
python main.py --mode continuous
```

This will:
- Initialize the model
- Update predictions daily
- Retrain weekly
- Save opinions to `results/smartmoney_opinion.csv`
- Save model checkpoints periodically

Press Ctrl+C to stop.

## Understanding the Output

### Smart Money Opinion Score (0-100)

- **0-40**: Maximum bearishness (smart money positioned for downside)
- **40-60**: Neutral/uncertain
- **60-100**: Maximum bullishness (smart money positioning suggests upside)

### Trading Signals

Based on the opinion score:

- **Opinion > 60**: Go long BTC (smart money bullish)
- **Opinion < 40**: Go flat (smart money bearish)

## Configuration

Edit `config.py` to adjust:

- Lookback periods for features
- Model hyperparameters (C, epsilon, gamma for SVR)
- Training/test split ratios
- Trading thresholds
- Update frequencies for continuous mode

## Data Sources

**Note**: Currently uses synthetic Bitfinex shorts data for demonstration.

To use real data:

1. Export Bitfinex BTCUSD shorts from TradingView to CSV
2. Update `src/data/fetcher.py` to load from CSV, or
3. Use a data provider API that offers Bitfinex margin data

Example CSV format:
```
timestamp,close
2023-01-01,45000
2023-01-02,45200
...
```

Then use:
```python
from src.data.fetcher import DataFetcher
fetcher = DataFetcher(data_dir)
df = fetcher.load_from_csv("btc_price.csv", "bitfinex_shorts.csv")
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'ccxt'"

Install dependencies:
```bash
pip install -r requirements.txt
```

### "Insufficient samples"

Reduce `min_train_samples` in `config.py` or fetch more historical data.

### Continuous mode stops updating

Check logs in `smart_money.log` for errors. Ensure you have internet connection for data fetching.

