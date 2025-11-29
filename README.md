# BTC Smart Money Bullishness Indicator

A machine learning-based indicator that predicts Bitcoin's bullishness (0-100) using Bitfinex BTCUSD shorts data and Support Vector Machine regression.

## Features

- **Data Ingestion**: Fetches Bitfinex BTCUSD shorts and BTC price data
- **Feature Engineering**: 30+ features derived from shorts positioning, price action, and divergences
- **ML Model**: Support Vector Machine Regressor (SVR) trained to predict future returns
- **Continuous Backtesting**: Walk-forward validation loop that continuously adapts to market conditions
- **Momentum Indicator**: Generates a 0-100 bullishness score updated in real-time

## Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   └── fetcher.py          # Data fetching from exchanges
│   ├── features/
│   │   ├── __init__.py
│   │   └── engineering.py      # Feature engineering module
│   ├── model/
│   │   ├── __init__.py
│   │   └── trainer.py          # SVR model training
│   ├── backtest/
│   │   ├── __init__.py
│   │   └── engine.py           # Backtesting framework
│   └── indicator/
│       ├── __init__.py
│       └── continuous.py       # Continuous training loop
├── data/
│   ├── raw/                    # Raw data storage
│   └── processed/              # Processed data
├── models/                     # Trained model checkpoints
├── results/                    # Backtest results and plots
├── config.py                   # Configuration
├── main.py                     # Main entry point
├── Makefile                    # Build automation
└── requirements.txt

```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Quick Start

Just type `make` to see all available commands:

```bash
make
```

### Main Commands

**Run continuously (recommended):**
```bash
make run
```

**Train model once:**
```bash
make train
```

**Run backtest:**
```bash
make backtest
```

**Walk-forward backtest:**
```bash
make walk-forward
```

### Setup Commands

**First time setup:**
```bash
make setup          # Creates venv and installs dependencies
```

**Install dependencies:**
```bash
make install        # Install dependencies
make install-dev    # Install with dev dependencies
```

**Check system:**
```bash
make check          # Verify project structure
make status         # Check system status
```

### Utility Commands

```bash
make refresh-data   # Force refresh data from exchanges
make view-logs      # View application logs
make view-results   # View latest results
make clean          # Clean generated files
make clean-all      # Clean everything including data
```

### Direct Python Usage

You can also run directly:
```bash
python main.py --mode continuous
python main.py --mode train
python main.py --mode backtest
python main.py --mode walk-forward
```

## Configuration

Edit `config.py` to adjust:
- Lookback periods
- Training windows
- Model hyperparameters
- Data sources

## Output

The indicator generates:
- `smartmoney_opinion.csv`: Daily 0-100 bullishness scores
- Backtest equity curves and performance metrics
- Model checkpoints saved periodically

## Visualization

A Jupyter notebook is included for interactive visualization:

```bash
# Setup Jupyter kernel (first time)
make setup-kernel

# Launch notebook
make notebook
```

Or open `notebooks/plot_indicator.ipynb` directly. The notebook plots:
- BTCUSD price over time
- Smart money bullishness indicator (0-100)
- Trading signals and thresholds
- Statistics and signal distribution

## Documentation

- **[QUICKSTART.md](QUICKSTART.md)**: Quick start guide with examples
- **[ARCHITECTURE.md](ARCHITECTURE.md)**: Detailed system architecture and design

## Feature List

The system extracts **30+ features** from Bitfinex shorts data:

**Level Features**: Z-scores, percentile ranks, distance to extremes, relative to MA

**Flow Features**: Rate of change, acceleration, cumulative changes

**Volatility Features**: Rolling volatility, direction persistence

**Divergence Features**: Price-shorts correlation, fading indicators, trend context

**Extreme Features**: Extreme flags, time since extremes, squeeze pressure

**Temporal Features**: Cyclic encoding of time-of-day and day-of-week

## Testing

Run the structure test before installing dependencies:

```bash
python test_structure.py
```

## License

MIT

