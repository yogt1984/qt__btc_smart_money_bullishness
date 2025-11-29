# Architecture Overview

## System Design

The BTC Smart Money Bullishness Indicator is built as a modular system with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    Main Entry Point                          │
│                     (main.py)                                │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
┌──────────────┐ ┌──────────┐ ┌─────────────┐
│ Data Layer   │ │ Features │ │ Model Layer │
│ (fetcher.py) │ │(engineering)│  (trainer.py)│
└──────┬───────┘ └─────┬─────┘ └──────┬──────┘
       │               │               │
       └───────────────┼───────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌─────────────┐
│ Backtest     │ │ Continuous   │ │ Indicator   │
│ (engine.py)  │ │ (continuous) │ │ Output      │
└──────────────┘ └──────────────┘ └─────────────┘
```

## Components

### 1. Data Layer (`src/data/fetcher.py`)

**Responsibility**: Fetch and manage data from exchanges

**Key Functions**:
- `fetch_btc_price()`: Gets BTC price from Bitfinex
- `fetch_bitfinex_shorts()`: Gets Bitfinex shorts data (currently synthetic)
- `get_combined_data()`: Combines price and shorts into single DataFrame
- `load_from_csv()`: Load data from CSV files (for TradingView exports)

**Output**: DataFrame with `price`, `shorts`, and `volume` columns

### 2. Feature Engineering (`src/features/engineering.py`)

**Responsibility**: Transform raw data into 30+ ML features

**Feature Categories**:

**A. Level Features** (normalization)
- Z-scores (14, 60, 180 day windows)
- Percentile ranks
- Distance to historical extremes
- Relative to moving averages
- Log transformation

**B. Flow Features** (change/rate)
- Day-over-day changes
- Rate of change (ROC) over multiple windows
- Acceleration (second derivative)
- Cumulative changes

**C. Volatility Features**
- Rolling volatility of shorts changes
- Relative volatility
- Direction persistence (streaks)

**D. Divergence Features** (smart money signal)
- Sign alignment between price and shorts
- Correlation between price and shorts changes
- Fading behavior indicators
- Divergence magnitude
- Trend context

**E. Extreme Features**
- Extreme flags (z-score > 2.0)
- Time since last extreme
- Local max/min detection
- Squeeze pressure index

**F. Temporal Features**
- Cyclic encoding of hour/day-of-week

**Output**: DataFrame with original columns + 30+ feature columns

### 3. Model Training (`src/model/trainer.py`)

**Responsibility**: Train SVR model to predict bullishness score

**Target Variable**:
- Future return (3 days ahead) → normalized to [0, 100]
  - 0 = maximum bearishness
  - 100 = maximum bullishness

**Model**: Support Vector Machine Regressor (SVR)
- Kernel: RBF
- Configurable: C, epsilon, gamma

**Key Functions**:
- `train()`: Train model on data
- `predict()`: Generate predictions
- `save()`/`load()`: Persist model

**Output**: Trained model + predictions

### 4. Backtesting (`src/backtest/engine.py`)

**Responsibility**: Test strategy performance

**Strategy Rules**:
- Opinion > 60 → Long BTC
- Opinion < 40 → Flat
- Otherwise → Maintain position

**Metrics Calculated**:
- Total return (strategy vs buy-and-hold)
- Annualized return
- Sharpe ratio
- Max drawdown
- Win rate

**Walk-Forward Backtest**:
- Continuously retrain on rolling windows
- Test on out-of-sample periods
- Measure how model adapts over time

**Output**: Equity curves + performance metrics

### 5. Continuous Indicator (`src/indicator/continuous.py`)

**Responsibility**: Run continuous training/prediction loop

**Workflow**:
1. Initialize: Fetch data, create features, train initial model
2. Update loop:
   - Fetch latest data
   - Create features
   - Retrain periodically (e.g., weekly)
   - Generate predictions
   - Save opinions to CSV
   - Save model checkpoints

**Output**: 
- `results/smartmoney_opinion.csv`: Daily opinion scores
- Model checkpoints in `models/`

## Data Flow

```
1. Data Fetching
   Exchange APIs → DataFetcher → Raw DataFrame

2. Feature Engineering
   Raw DataFrame → FeatureEngineer → Feature DataFrame

3. Model Training
   Feature DataFrame → ModelTrainer → Trained Model + Predictions

4. Backtesting
   Predictions → BacktestEngine → Performance Metrics

5. Continuous Loop
   [Fetch → Feature → Train → Predict → Save] → Repeat
```

## Configuration (`config.py`)

Centralized configuration for:
- Paths and directories
- Feature engineering parameters
- Model hyperparameters
- Training/backtest windows
- Strategy thresholds
- Update frequencies

## Key Design Decisions

1. **Modularity**: Each component is independent and testable
2. **Walk-Forward Validation**: Prevents look-ahead bias
3. **Feature Engineering**: Rich set of features capturing multiple aspects of smart money behavior
4. **Continuous Adaptation**: Model retrains periodically to adapt to changing market conditions
5. **Production-Ready**: Saves checkpoints, logs, and outputs for monitoring

## Extensibility

Easy to extend:
- Add new features in `FeatureEngineer`
- Switch to different ML models in `ModelTrainer`
- Modify trading strategy in `BacktestEngine`
- Add new data sources in `DataFetcher`

